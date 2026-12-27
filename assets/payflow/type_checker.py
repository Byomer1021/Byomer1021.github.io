"""
PayFlow type checker.

What it promises
----------------
A program it accepts either finishes or stops with one of the faults listed in
`interpreter.FAULTS`.  It never stops because two values do not fit together.
tests/test_soundness.py holds the checker to that with random programs, and
tests/test_operators.py with every operator on every pair of types.

Currencies
----------
In the source, `money` in a signature does not say which currency it is.  The
version of this file handed in for the course read it as "any currency", so
`a + b` on two parameters was accepted and adding dollars to euros stopped the
program while it ran.

Here every `money` in a signature stands for a currency that is not known yet
(`Cur`).  Checking the body of the function finds out which of them have to be
the same and which have to be a certain currency:

    fn add(a: money, b: money) -> money { return a + b; }
        a, b and the result are in one currency, whichever that is
    fn fee(p: money) -> money { return p + 1.00 USD; }
        p and the result are in dollars

Every call is then held to that.  A function may call functions declared later
or itself, so the bodies are checked in rounds until no signature changes.
Each round can only tie more currencies together and there are finitely many,
so this ends.

Entry points
------------
  check(program)        raises PayflowTypeError if anything is wrong.  The
                        exception is the first error, `.errors` holds them all.
  signatures(program)   the function headers with the currencies filled in.
"""

from dataclasses import dataclass
from decimal import Decimal
from difflib import get_close_matches
from typing import Dict, List, Optional, Tuple

from ast_nodes import (
    Node, Program, RecordDecl, PlanDecl, PaywallDecl, FnDecl, Block, TypeRef,
    ReturnStmt, IfStmt, ShowStmt, ExprStmt,
    BinOp, SplitExpr, UnaryOp,
    IntLit, DecLit, MoneyLit, PercentLit, DurationLit,
    StringLit, BoolLit, Ident, Call, FieldAccess, RecordExpr,
)
from money import LIMIT, MINOR_UNITS, round_money


# ===========================================================================
# Errors
# ===========================================================================

class PayflowTypeError(Exception):
    """A type error with its line.  The exception that `check` raises is the
    first one in the file and carries all of them in `.errors`."""
    def __init__(self, line: int, reason: str):
        super().__init__(f"Type error at line {line}: {reason}")
        self.line = line
        self.reason = reason
        self.errors: List["PayflowTypeError"] = [self]


# ===========================================================================
# Currencies: known, or still to be found out
# ===========================================================================

class Cur:
    """One currency.  `code` is None while it is unknown.  When two of them
    turn out to be the same, one points to the other (`up`), so `find` always
    leads to a single representative.  `line` remembers where that happened."""
    __slots__ = ("code", "up", "line")

    def __init__(self, code: Optional[str] = None):
        self.code = code
        self.up: Optional["Cur"] = None
        self.line: Optional[int] = None


def find(c: Cur) -> Cur:
    while c.up is not None:
        c = c.up
    return c


def tie(a: Cur, b: Cur, line: int) -> bool:
    """Make `a` and `b` the same currency.  False if they already are two
    different ones."""
    a, b = find(a), find(b)
    if a is b:
        return True
    if a.code and b.code:
        return a.code == b.code
    if a.code:
        a, b = b, a
    a.up = b
    if b.line is None:
        b.line = line
    return True


# ===========================================================================
# Types
# ===========================================================================

class Type:
    name = "?"

    def __repr__(self) -> str:
        return self.name


class IntT(Type):      name = "int"
class FloatT(Type):    name = "float"
class BoolT(Type):     name = "bool"
class StringT(Type):   name = "string"
class PercentT(Type):  name = "percent"
class DurationT(Type): name = "duration"


class ErrorT(Type):
    """The type of something that has already been reported.  It fits
    everywhere, so one mistake does not cause a second message."""
    name = "<error>"


@dataclass(eq=False, repr=False)
class MoneyT(Type):
    cur: Cur

    def __repr__(self) -> str:
        code = find(self.cur).code
        return f"money({code})" if code else "money"


@dataclass(eq=False, repr=False)
class RecordT(Type):
    """Records are told apart by name, never by their fields.  `curs` holds one
    currency for every amount inside the record, in the order of the fields."""
    record: str
    curs: Tuple[Cur, ...] = ()

    def __repr__(self) -> str:
        return self.record


PRIMITIVES = {t.name: t() for t in
              (IntT, FloatT, BoolT, StringT, PercentT, DurationT)}

# What a plan may say about itself.  Anything else is a typing mistake, since
# nothing in the language could ever read it.
PLAN_FIELDS = ("price", "period", "trial", "tier")


def currencies(t: Type) -> Tuple[Cur, ...]:
    if isinstance(t, MoneyT):
        return (t.cur,)
    if isinstance(t, RecordT):
        return t.curs
    return ()


def renamed(t: Type, names: Dict[Cur, Cur]) -> Type:
    """The same type with its own set of unknown currencies.  Used at every
    call, so that `half(2.00 USD)` and `half(2.00 EUR)` do not meet.  `names`
    maps old to new and is shared by all types of one signature."""
    def new(c: Cur) -> Cur:
        c = find(c)
        if c.code:
            return Cur(c.code)
        return names.setdefault(c, Cur())
    if isinstance(t, MoneyT):
        return MoneyT(new(t.cur))
    if isinstance(t, RecordT):
        return RecordT(t.record, tuple(new(c) for c in t.curs))
    return t


def is_number(t: Type) -> bool:
    return isinstance(t, (IntT, FloatT))


# ===========================================================================
# What is known about the declarations
# ===========================================================================

@dataclass
class FnSig:
    params: List[Tuple[str, Type]]
    ret: Type
    decl: FnDecl


@dataclass
class RecordInfo:
    fields: Dict[str, Type]
    curs: Tuple[Cur, ...]


class Scope:
    """Names to types, looked up from the inside out."""
    def __init__(self, parent: Optional["Scope"] = None, **names: Type):
        self.parent = parent
        self.names: Dict[str, Type] = dict(names)

    def lookup(self, name: str) -> Optional[Type]:
        if name in self.names:
            return self.names[name]
        return self.parent.lookup(name) if self.parent else None


# ===========================================================================
# The checker
# ===========================================================================

class TypeChecker:

    def check(self, program: Program) -> None:
        self.errors: List[PayflowTypeError] = []
        self.decls: Dict[str, Node] = {}
        self.records: Dict[str, RecordInfo] = {}
        self.plans: Dict[str, Dict[str, Type]] = {}
        self.fns: Dict[str, FnSig] = {}
        # id of an expression -> its type, for the soundness test
        self.types: Dict[int, Type] = {}

        # Names first, then headers, then bodies.  This is what lets a
        # declaration use another one that comes later in the file.
        paywalls = self._collect(program)
        for name, decl in self.decls.items():
            if isinstance(decl, RecordDecl):
                self._record(name)
        for name, decl in self.decls.items():
            if isinstance(decl, PlanDecl):
                self._plan_header(decl)
            elif isinstance(decl, FnDecl):
                self._fn_header(decl)
        self._refuse_circular_plans()

        reported = len(self.errors)
        while True:
            before = self._shape()
            del self.errors[reported:]      # the last round reports
            for name in self.plans:
                self._check_plan(self.decls[name])
            for sig in self.fns.values():
                self._check_fn(sig)
            if self._shape() == before:
                break
        for decl in paywalls:
            self._check_paywall(decl)

        if self.errors:
            self.errors.sort(key=lambda e: e.line)
            first = self.errors[0]
            first.errors = self.errors
            raise first

    def _error(self, line: int, reason: str) -> Type:
        self.errors.append(PayflowTypeError(line, reason))
        return ErrorT()

    def _shape(self) -> List[object]:
        """Which currencies are known and which are tied together, over all
        signatures.  Two equal shapes mean that a round changed nothing."""
        number: Dict[Cur, int] = {}
        shape: List[object] = []
        for sig in self.fns.values():
            for t in [t for _, t in sig.params] + [sig.ret]:
                for c in map(find, currencies(t)):
                    shape.append(c.code or number.setdefault(c, len(number)))
        for fields in self.plans.values():
            for t in fields.values():
                for c in map(find, currencies(t)):
                    shape.append(c.code or number.setdefault(c, len(number)))
        return shape

    # -- declarations --------------------------------------------------------

    def _collect(self, program: Program) -> List[PaywallDecl]:
        """Records, plans, functions and paywalls share one set of names
        (specification, section 6.1)."""
        paywalls = []
        for decl in program.decls:
            first = self.decls.get(decl.name)
            if first is not None:
                self._error(decl.line,
                            f"`{decl.name}` is already declared at line {first.line}")
                continue
            self.decls[decl.name] = decl
            if isinstance(decl, PaywallDecl):
                paywalls.append(decl)
        return paywalls

    def _type(self, ref: TypeRef) -> Type:
        if ref.name == "money":
            return MoneyT(Cur(ref.currency))
        if ref.name in PRIMITIVES:
            return PRIMITIVES[ref.name]
        if isinstance(self.decls.get(ref.name), RecordDecl):
            info = self._record(ref.name)
            if info is None:
                return self._error(
                    ref.line, f"record `{ref.name}` contains itself, "
                              f"so no value of it could ever be written")
            return RecordT(ref.name, tuple(Cur(find(c).code) for c in info.curs))
        return self._error(ref.line, f"unknown type `{ref.name}`")

    def _record(self, name: str) -> Optional[RecordInfo]:
        """The fields of a record, worked out when first needed.  None while
        that is still going on, which means the record contains itself."""
        if name in self.records:
            return self.records[name]
        self.records[name] = None
        fields: Dict[str, Type] = {}
        for f in self.decls[name].fields:
            if f.name in fields:
                self._error(f.line, f"duplicate field `{f.name}` in record `{name}`")
                continue
            fields[f.name] = self._type(f.type_)
        info = RecordInfo(fields, tuple(c for t in fields.values() for c in currencies(t)))
        self.records[name] = info
        return info

    def _plan_header(self, decl: PlanDecl) -> None:
        kinds = {"price": MoneyT(Cur()), "period": DurationT(),
                 "trial": DurationT(), "tier": IntT()}
        fields: Dict[str, Type] = {}
        for f in decl.fields:
            if f.name in fields:
                self._error(f.line, f"plan `{decl.name}` sets `{f.name}` twice")
            elif f.name not in kinds:
                near = get_close_matches(f.name, PLAN_FIELDS, n=1)
                self._error(f.line, f"a plan has no field `{f.name}`" +
                            (f", did you mean `{near[0]}`?" if near else
                             ", only " + ", ".join(PLAN_FIELDS)))
            else:
                fields[f.name] = kinds[f.name]
        if "price" not in fields:
            self._error(decl.line, f"plan `{decl.name}` has no `price`")
        self.plans[decl.name] = fields

    def _fn_header(self, decl: FnDecl) -> None:
        params: List[Tuple[str, Type]] = []
        for p in decl.params:
            if p.name in (name for name, _ in params):
                self._error(p.line, f"duplicate parameter `{p.name}` in "
                                    f"function `{decl.name}`")
            params.append((p.name, self._type(p.type_)))
        self.fns[decl.name] = FnSig(params, self._type(decl.return_type), decl)

    def _refuse_circular_plans(self) -> None:
        """A function may call itself, a plan may not need its own fields."""
        uses = {}
        for name, decl in self.decls.items():
            if name in self.plans or name in self.fns:
                hidden = {p.name for p in getattr(decl, "params", ())}
                uses[name] = {n for n in _names_used(decl)
                              if (n in self.plans or n in self.fns) and n not in hidden}
        for name in self.plans:
            seen, todo = set(), list(uses[name])
            while todo:
                n = todo.pop()
                if n not in seen:
                    seen.add(n)
                    todo.extend(uses[n])
            if name in seen:
                self._error(self.decls[name].line,
                            f"plan `{name}` is defined in terms of itself")

    # -- bodies --------------------------------------------------------------

    def _check_plan(self, decl: PlanDecl) -> None:
        fields = self.plans[decl.name]
        done = set()
        for f in decl.fields:
            got = self._expr(f.value, Scope())
            if f.name not in fields or f.name in done:
                continue                    # already reported
            done.add(f.name)
            if self._fits(fields[f.name], got, f.line) is not True:
                self._error(f.line, f"`{f.name}` of a plan is {fields[f.name].name}"
                            if not isinstance(fields[f.name], MoneyT)
                            else f"`{f.name}` of a plan is money, got {got}")

    def _check_fn(self, sig: FnSig) -> None:
        scope = Scope(**dict(sig.params))
        if not self._block(sig.decl.body, scope, sig):
            self._error(sig.decl.line, f"function `{sig.decl.name}` can reach "
                                       f"its end without a `return`")

    def _check_paywall(self, decl: PaywallDecl) -> None:
        # The host supplies `region`, and only a paywall can see it.
        scope = Scope(region=StringT())
        for clause in decl.when_clauses:
            t = self._expr(clause.condition, scope)
            if not isinstance(t, (BoolT, ErrorT)):
                self._error(clause.line, f"`when` condition must be bool, got {t}")
            self._block(clause.body, Scope(scope), None)
        self._block(decl.default_block, Scope(scope), None)

    # -- statements ----------------------------------------------------------

    def _block(self, block: Block, scope: Scope, fn: Optional[FnSig]) -> bool:
        """Check the statements.  True if every way through them ends in a
        `return`."""
        returns = False
        for stmt in block.stmts:
            returns = self._stmt(stmt, scope, fn) or returns
        return returns

    def _stmt(self, stmt, scope: Scope, fn: Optional[FnSig]) -> bool:
        if isinstance(stmt, ReturnStmt):
            got = self._expr(stmt.value, scope)
            if fn is None:
                self._error(stmt.line, "`return` is not allowed outside a function body")
            else:
                self._check_return(stmt, fn, got)
            return True

        if isinstance(stmt, IfStmt):
            t = self._expr(stmt.condition, scope)
            if not isinstance(t, (BoolT, ErrorT)):
                self._error(stmt.line, f"`if` condition must be bool, got {t}")
            then = self._block(stmt.then_block, Scope(scope), fn)
            if stmt.else_block is None:
                return False
            return self._block(stmt.else_block, Scope(scope), fn) and then

        if isinstance(stmt, ShowStmt):
            if fn is not None:
                self._error(stmt.line, "`show` belongs in a paywall, functions are pure")
            if stmt.plan_name not in self.plans:
                self._error(stmt.line, f"unknown plan `{stmt.plan_name}` in `show` statement")
            for what, value, want in (("at <expr>", stmt.at_price, MoneyT),
                                      ("with trial <expr>", stmt.with_trial, DurationT)):
                if value is not None:
                    t = self._expr(value, scope)
                    if not isinstance(t, (want, ErrorT)):
                        kind = "money" if want is MoneyT else "duration"
                        self._error(stmt.line, f"`show … {what}` requires {kind}, got {t}")
            return False

        if isinstance(stmt, ExprStmt):
            self._expr(stmt.expr, scope)
            return False

        raise AssertionError(f"unknown statement {type(stmt).__name__}")

    def _check_return(self, stmt: ReturnStmt, fn: FnSig, got: Type) -> None:
        fits = self._fits(fn.ret, got, stmt.line)
        if fits is True:
            return
        declared = fn.decl.return_type.currency
        if fits is False or declared:
            want = f"money({declared})" if declared else fn.ret
            self._error(stmt.line, f"function declares return type {want}, "
                                   f"but `return` produces {got}")
        else:
            self._error(stmt.line, f"function `{fn.decl.name}` returns {fits[0]} in one "
                                   f"place and {fits[1]} here, a result has one currency")

    # -- do these two types go together? --------------------------------------

    def _fits(self, want: Type, got: Type, line: int):
        """May a `got` stand where a `want` is needed?

        True if so, and their currencies are tied together on the way.  False
        if they are different kinds of thing.  A pair of codes if only the
        currencies clash.  An `int` may stand for a `float`, nothing else is
        converted."""
        if isinstance(want, ErrorT) or isinstance(got, ErrorT):
            return True
        if isinstance(want, FloatT) and isinstance(got, IntT):
            return True
        if type(want) is not type(got):
            return False
        if isinstance(want, RecordT) and want.record != got.record:
            return False
        for a, b in zip(currencies(want), currencies(got)):
            if not tie(a, b, line):
                return find(a).code, find(b).code
        return True

    # -- expressions ---------------------------------------------------------

    def _expr(self, expr, scope: Scope) -> Type:
        t = self._EXPR[type(expr)](self, expr, scope)
        self.types[id(expr)] = t
        return t

    def _int(self, expr: IntLit, scope: Scope) -> Type:
        if expr.value >= LIMIT:
            return self._error(expr.line, "number too large, the limit is 15 digits")
        return IntT()

    def _dec(self, expr: DecLit, scope: Scope) -> Type:
        if Decimal(expr.value) >= LIMIT:
            return self._error(expr.line, "number too large, the limit is 15 digits")
        return FloatT()

    def _money(self, expr: MoneyLit, scope: Scope) -> Type:
        amount = Decimal(expr.amount)
        if amount >= LIMIT:
            return self._error(expr.line, "number too large, the limit is 15 digits")
        if round_money(amount, expr.currency) != amount:
            digits = MINOR_UNITS[expr.currency]
            return self._error(expr.line, f"{expr.amount} {expr.currency} cannot be paid, "
                               f"{expr.currency} has {digits or 'no'} decimals")
        return MoneyT(Cur(expr.currency))

    def _percent(self, expr: PercentLit, scope: Scope) -> Type:
        # Nothing calculates with percents, so a program can only hold the
        # ones that are written in it.  Checking those is checking all.
        if Decimal(expr.value) > 100:
            return self._error(expr.line, f"{expr.value}% is outside the legal "
                                          f"range [0%, 100%]")
        return PercentT()

    def _duration(self, expr: DurationLit, scope: Scope) -> Type:
        if expr.amount >= LIMIT:
            return self._error(expr.line, "number too large, the limit is 15 digits")
        return DurationT()

    def _ident(self, expr: Ident, scope: Scope) -> Type:
        t = scope.lookup(expr.name)
        if t is not None:
            return t
        if expr.name in self.plans:
            return self._error(expr.line, f"`{expr.name}` is a plan, read one of its "
                                          f"fields as in `{expr.name}.price`")
        return self._error(expr.line, f"undefined name `{expr.name}`")

    def _field(self, expr: FieldAccess, scope: Scope) -> Type:
        target = expr.target
        if isinstance(target, Ident) and scope.lookup(target.name) is None \
                and target.name in self.plans:
            fields = self.plans[target.name]
            if expr.field_name not in fields:
                return self._error(expr.line, f"plan `{target.name}` has no "
                                              f"`{expr.field_name}`")
            return fields[expr.field_name]

        t = self._expr(target, scope)
        if isinstance(t, ErrorT):
            return t
        if not isinstance(t, RecordT):
            return self._error(expr.line, f"field access requires a record value, got {t}")
        info = self.records[t.record]
        if expr.field_name not in info.fields:
            return self._error(expr.line, f"record `{t.record}` has no field "
                                          f"`{expr.field_name}`")
        return renamed(info.fields[expr.field_name], dict(zip(info.curs, t.curs)))

    def _record_expr(self, expr: RecordExpr, scope: Scope) -> Type:
        given = [(name, value, self._expr(value, scope)) for name, value in expr.fields]
        if not isinstance(self.decls.get(expr.name), RecordDecl):
            return self._error(expr.line, f"`{expr.name}` is not a record")
        info = self.records[expr.name]
        made = RecordT(expr.name, tuple(Cur(find(c).code) for c in info.curs))
        own = dict(zip(info.curs, made.curs))
        seen = set()
        for name, value, got in given:
            if name in seen:
                self._error(value.line, f"field `{name}` is given twice")
            elif name not in info.fields:
                self._error(value.line, f"record `{expr.name}` has no field `{name}`")
            else:
                want = renamed(info.fields[name], own)
                if self._fits(want, got, value.line) is not True:
                    self._error(value.line, f"field `{name}` of record `{expr.name}` "
                                            f"is {want}, got {got}")
            seen.add(name)
        missing = [f"`{n}`" for n in info.fields if n not in seen]
        if missing:
            self._error(expr.line, f"record `{expr.name}` needs {', '.join(missing)} too")
        return made

    def _call(self, expr: Call, scope: Scope) -> Type:
        args = [self._expr(a, scope) for a in expr.args]
        name = expr.callee
        sig = self.fns.get(name)
        if sig is None:
            if isinstance(self.decls.get(name), RecordDecl):
                fields = ", ".join(f"{f}: …" for f in self.records[name].fields)
                return self._error(expr.line, f"`{name}` is a record, name its fields "
                                              f"as in `{name}({fields})`")
            return self._error(expr.line, f"call to undefined function `{name}`")
        if len(args) != len(sig.params):
            self._error(expr.line, f"function `{name}` expects {len(sig.params)} "
                                   f"argument(s), got {len(args)}")
            return renamed(sig.ret, {})

        names: Dict[Cur, Cur] = {}
        wanted = [renamed(t, names) for _, t in sig.params]
        result = renamed(sig.ret, names)
        for i, (arg, got, want) in enumerate(zip(expr.args, args, wanted)):
            pname, declared = sig.params[i]
            fits = self._fits(want, got, arg.line)
            if fits is True:
                continue
            if fits is not False:
                together = self._share_a_currency(sig, i, want, got)
                if len(together) > 1:
                    self._error(arg.line, f"function `{name}` needs "
                                f"{' and '.join(together)} in one currency, "
                                f"got {fits[0]} and {fits[1]}")
                    continue
            self._error(arg.line, f"function `{name}` expects argument {i + 1} "
                                  f"({pname}) of type {declared}, got {got}")
        return result

    def _share_a_currency(self, sig: FnSig, i: int, want: Type, got: Type) -> List[str]:
        """The parameters that have to be in the same currency as parameter i,
        for a message that names them.  Empty if the function itself asks for
        one certain currency."""
        for own, a, b in zip(currencies(sig.params[i][1]), currencies(want), currencies(got)):
            own, a, b = find(own), find(a), find(b)
            if a.code and b.code and a.code != b.code:
                if own.code:
                    return []
                return [f"`{n}`" for n, t in sig.params
                        if any(find(c) is own for c in currencies(t))]
        return []

    def _unary(self, expr: UnaryOp, scope: Scope) -> Type:
        t = self._expr(expr.operand, scope)
        if isinstance(t, ErrorT):
            return t
        if expr.op == "-":
            if not is_number(t):
                return self._error(expr.line, f"unary `-` requires int or float, got {t}")
            return t
        if not isinstance(t, BoolT):
            return self._error(expr.line, f"unary `!` requires bool, got {t}")
        return t

    def _split(self, expr: SplitExpr, scope: Scope) -> Type:
        left = self._expr(expr.left, scope)
        right = self._expr(expr.right, scope)
        if not isinstance(right, (PercentT, ErrorT)):
            self._error(expr.line, f"right operand of `split` must be percent, got {right}")
        if isinstance(left, (MoneyT, ErrorT)):
            return left
        return self._error(expr.line, f"left operand of `split` must be money, got {left}")

    def _binop(self, expr: BinOp, scope: Scope) -> Type:
        op, line = expr.op, expr.line
        lt = self._expr(expr.left, scope)
        rt = self._expr(expr.right, scope)
        gives_bool = op not in ("+", "-", "*", "/")
        if isinstance(lt, ErrorT) or isinstance(rt, ErrorT):
            return BoolT() if gives_bool else ErrorT()

        if op in ("&&", "||"):
            if not (isinstance(lt, BoolT) and isinstance(rt, BoolT)):
                self._error(line, f"`{op}` requires bool operands, got {lt} and {rt}")
            return BoolT()

        if gives_bool:
            ordered = op not in ("==", "!=")
            if ordered and not (is_number(lt) and is_number(rt)) and \
                    not (type(lt) is type(rt) and isinstance(lt, (MoneyT, DurationT))):
                self._error(line, f"`{op}` requires numeric, money, or duration operands, "
                                  f"got {lt} and {rt}")
                return BoolT()
            fits = True if is_number(lt) and is_number(rt) else self._fits(lt, rt, line)
            if fits is False:
                self._error(line, f"cannot compare {lt} and {rt} for equality")
            elif fits is not True:
                self._error(line, f"cannot {'order' if ordered else 'compare'} money in "
                                  f"different currencies ({fits[0]} vs {fits[1]})")
            return BoolT()

        # int and int stays int, except for `/`: 7 / 2 is 3.5 and not an int.
        if is_number(lt) and is_number(rt):
            both_int = isinstance(lt, IntT) and isinstance(rt, IntT)
            return IntT() if both_int and op != "/" else FloatT()

        if isinstance(lt, MoneyT) and isinstance(rt, MoneyT) and op in ("+", "-"):
            fits = self._fits(lt, rt, line)
            if fits is not True:
                return self._error(line, f"cannot {op} money in different currencies "
                                         f"({fits[0]} vs {fits[1]})")
            return lt
        if isinstance(lt, MoneyT) and is_number(rt) and op in ("*", "/"):
            return lt
        if is_number(lt) and isinstance(rt, MoneyT) and op == "*":
            return rt
        if isinstance(lt, DurationT) and isinstance(rt, DurationT) and op in ("+", "-"):
            return lt

        if isinstance(lt, MoneyT) and is_number(rt) or is_number(lt) and isinstance(rt, MoneyT):
            return self._error(line, f"cannot {op} {lt} and {rt}, PayFlow does not turn "
                                     f"numbers into money")
        if isinstance(lt, PercentT) or isinstance(rt, PercentT):
            return self._error(line, f"`percent` does not take part in arithmetic, use "
                                     f"`split` instead (got {lt} {op} {rt})")
        return self._error(line, f"`{op}` is not defined on {lt} and {rt}")

    _EXPR = {
        IntLit: _int, DecLit: _dec, MoneyLit: _money, PercentLit: _percent,
        DurationLit: _duration, StringLit: lambda self, e, s: StringT(),
        BoolLit: lambda self, e, s: BoolT(), Ident: _ident, FieldAccess: _field,
        RecordExpr: _record_expr, Call: _call, UnaryOp: _unary,
        SplitExpr: _split, BinOp: _binop,
    }

    # -- what was found out ---------------------------------------------------

    def signature(self, name: str) -> str:
        """The header of a function with its currencies.  The ones that are
        still open get a letter, and the same letter means the same currency."""
        sig = self.fns[name]
        letters: Dict[Cur, str] = {}

        def show(t: Type) -> str:
            own = [find(c) for c in currencies(t)]
            text = [c.code or letters.setdefault(c, "abcdefghijklmnopqrstuvwxyz"[len(letters) % 26])
                    for c in own]
            if isinstance(t, RecordT):
                return t.record + (f"({', '.join(text)})" if text else "")
            return f"money({text[0]})" if text else repr(t)

        params = ", ".join(f"{n}: {show(t)}" for n, t in sig.params)
        return f"fn {name}({params}) -> {show(sig.ret)}"


def _names_used(node) -> List[str]:
    """Every name a declaration calls or reads a field of."""
    found: List[str] = []
    todo = [node]
    while todo:
        n = todo.pop()
        if isinstance(n, Call):
            found.append(n.callee)
        elif isinstance(n, FieldAccess) and isinstance(n.target, Ident):
            found.append(n.target.name)
        for value in vars(n).values():
            for item in value if isinstance(value, list) else (value,):
                if isinstance(item, tuple):         # a field of a RecordExpr
                    item = item[1]
                if isinstance(item, Node):
                    todo.append(item)
    return found


# ===========================================================================
# Entry points
# ===========================================================================

def check(program: Program) -> None:
    """Raise PayflowTypeError if the program is not well typed."""
    TypeChecker().check(program)


def signatures(program: Program) -> List[str]:
    """The headers of all functions, with the currencies found out."""
    checker = TypeChecker()
    checker.check(program)
    return [checker.signature(name) for name in checker.fns]
