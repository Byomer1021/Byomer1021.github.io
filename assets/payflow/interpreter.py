"""
PayFlow interpreter.

Runs a program that the type checker has accepted.  It follows the
operational semantics of the specification, section 4:

  * [SPLIT]     `e1 split e2` evaluates left, then right, and rounds to the
                minor unit of e1's currency with banker's rounding.  Rounding
                happens at each step of a chain, not once at the end.
  * [PAYWALL-*] The `when` clauses are tried in source order.  The first one
                that holds runs and the rest are skipped.  If none does, the
                mandatory `default` runs.  The host supplies `region`.
  * `&&` and `||` short-circuit.  Operands and arguments are evaluated from
    left to right.

An accepted program can stop for the reasons in FAULTS and for no other.  The
interpreter still looks at every value it is given and raises InternalError
when two do not fit together.  That can only mean a hole in the type checker,
and it is what the tests in tests/test_soundness.py look for.
"""

import sys
from dataclasses import dataclass
from decimal import Decimal, localcontext
from typing import Dict, Tuple

from ast_nodes import (
    Program, RecordDecl, PlanDecl, PaywallDecl, FnDecl,
    Block, ReturnStmt, IfStmt, ShowStmt, ExprStmt,
    BinOp, SplitExpr, UnaryOp,
    IntLit, DecLit, MoneyLit, PercentLit, DurationLit,
    StringLit, BoolLit, Ident, Call, FieldAccess, RecordExpr,
)
from money import CONTEXT, LIMIT, MINOR_UNITS, round_money


# ===========================================================================
# Ways to stop
# ===========================================================================

# Everything that can go wrong in a program the type checker has accepted.
FAULTS = (
    "division by zero",
    "number too large",         # LIMIT, 15 digits
    "price below zero",         # in a `show`
    "trial below zero",         # in a `show`
    "too many nested calls",    # MAX_CALLS
    "too many steps",           # MAX_STEPS
)

# There are no loops in PayFlow, so a program that does not end is one that
# keeps calling itself.  With these two limits every program ends.
MAX_CALLS = 1_000
MAX_STEPS = 1_000_000


class RuntimeFault(Exception):
    """One of FAULTS, with its line."""
    def __init__(self, line: int, kind: str, detail: str = ""):
        super().__init__(f"Runtime error at line {line}: {kind}"
                         + (f", {detail}" if detail else ""))
        self.line = line
        self.kind = kind


class InternalError(Exception):
    """Two values that do not fit together.  The type checker should have
    refused the program, so this is a mistake in PayFlow and not in it."""
    def __init__(self, line: int, reason: str):
        super().__init__(f"Internal error at line {line}: {reason}")
        self.line = line


# ===========================================================================
# Values
# ===========================================================================
#
# `int`, `bool` and `string` are Python's own, `float` is a Decimal, and the
# rest have a class here.

@dataclass(frozen=True)
class MoneyVal:
    amount: Decimal         # always a whole number of minor units
    currency: str

    def __str__(self) -> str:
        return f"{self.amount:.{MINOR_UNITS[self.currency]}f} {self.currency}"


@dataclass(frozen=True)
class PercentVal:
    value: Decimal          # 30% is Decimal("30")


@dataclass(frozen=True)
class DurationVal:
    """Months and days, kept apart: a year is 12 months and a week is 7 days,
    but a month is not a fixed number of days.

    To compare two durations a month counts as the average month of the
    calendar.  400 years are 4800 months and 146097 days, and working with
    those whole numbers keeps the comparison exact."""
    months: int = 0
    days: int = 0
    text: str = ""          # as written in the source, if it was

    @property
    def length(self) -> int:
        return self.months * 146_097 + self.days * 4_800

    def __eq__(self, other) -> bool:
        return isinstance(other, DurationVal) and self.length == other.length

    def __hash__(self) -> int:
        return hash(self.length)

    def __str__(self) -> str:
        if self.text:
            return self.text
        parts = [(n, unit) for n, unit in ((self.months, "month"), (self.days, "day")) if n]
        parts.sort(key=lambda part: part[0] < 0)        # the one that is taken off goes last
        text = ""
        for n, unit in parts or [(0, "day")]:
            sign = (" - " if n < 0 else " + ") if text else ("-" if n < 0 else "")
            text += f"{sign}{abs(n)} {unit}{'' if abs(n) == 1 else 's'}"
        return text


MONTHS_AND_DAYS = {"day": (0, 1), "week": (0, 7), "month": (1, 0), "year": (12, 0)}


@dataclass(frozen=True)
class RecordVal:
    record: str
    fields: Tuple[Tuple[str, object], ...]


KINDS = {int: "int", Decimal: "float", str: "string", bool: "bool",
         MoneyVal: "money", PercentVal: "percent", DurationVal: "duration",
         RecordVal: "record"}
NUMBERS = ("int", "float")


# What a block gives back when no `return` was reached in it.
NO_RETURN = object()


# ===========================================================================
# Interpreter
# ===========================================================================

class Interpreter:
    """Walk an AST and execute it."""

    def __init__(self, out=None):
        # `out` is the stream `show` writes to.
        self.out = out if out is not None else sys.stdout
        self.records: Dict[str, RecordDecl] = {}
        self.plans:   Dict[str, PlanDecl]   = {}
        self.fns:     Dict[str, FnDecl]     = {}
        self.calls = self.steps = 0

    def run(self, program: Program, region: str = "US") -> None:
        """Execute every paywall in source order with the given region."""
        for decl in program.decls:
            if   isinstance(decl, RecordDecl):  self.records[decl.name] = decl
            elif isinstance(decl, PlanDecl):    self.plans[decl.name]   = decl
            elif isinstance(decl, FnDecl):      self.fns[decl.name]     = decl
        self.calls = self.steps = 0

        # MAX_CALLS is the limit that counts.  Python's own is moved out of
        # the way, or programs would stop at a depth that depends on the host.
        before = sys.getrecursionlimit()
        sys.setrecursionlimit(max(before, 1_000_000))
        try:
            with localcontext(CONTEXT):
                for decl in program.decls:
                    if isinstance(decl, PaywallDecl):
                        self._run_paywall(decl, region)
        finally:
            sys.setrecursionlimit(before)

    # -- paywall -------------------------------------------------------------

    def _run_paywall(self, decl: PaywallDecl, region: str) -> None:
        env = {"region": region}
        for clause in decl.when_clauses:
            if self._truth(clause.condition, env):
                self._exec_block(clause.body, env)
                return                              # [PAYWALL-MATCH]
        self._exec_block(decl.default_block, env)   # [PAYWALL-DEFAULT]

    # -- statements ----------------------------------------------------------

    def _exec_block(self, block: Block, env: dict):
        """Run the statements.  Gives back the value of the first `return`,
        or NO_RETURN."""
        for stmt in block.stmts:
            value = self._exec(stmt, env)
            if value is not NO_RETURN:
                return value
        return NO_RETURN

    def _exec(self, stmt, env: dict):
        if isinstance(stmt, ReturnStmt):
            return self._eval(stmt.value, env)
        if isinstance(stmt, IfStmt):
            if self._truth(stmt.condition, env):
                return self._exec_block(stmt.then_block, env)
            if stmt.else_block is not None:
                return self._exec_block(stmt.else_block, env)
        elif isinstance(stmt, ShowStmt):
            self._exec_show(stmt, env)
        elif isinstance(stmt, ExprStmt):
            self._eval(stmt.expr, env)
        return NO_RETURN

    def _truth(self, expr, env: dict) -> bool:
        value = self._eval(expr, env)
        if not isinstance(value, bool):
            raise InternalError(expr.line, f"a condition was {KINDS[type(value)]}")
        return value

    def _exec_show(self, stmt: ShowStmt, env: dict) -> None:
        plan = self.plans.get(stmt.plan_name)
        if plan is None:
            raise InternalError(stmt.line, f"no plan `{stmt.plan_name}`")

        # The clauses of the statement win over the fields of the plan.  A
        # plan without a trial is shown without one.
        if stmt.at_price is not None:
            price = self._eval(stmt.at_price, env)
        else:
            price = self._plan_field(plan, "price", stmt.line)
        if stmt.with_trial is not None:
            trial = self._eval(stmt.with_trial, env)
        elif any(f.name == "trial" for f in plan.fields):
            trial = self._plan_field(plan, "trial", stmt.line)
        else:
            trial = None

        if not isinstance(price, MoneyVal):
            raise InternalError(stmt.line, f"the price was {KINDS[type(price)]}")
        if trial is not None and not isinstance(trial, DurationVal):
            raise InternalError(stmt.line, f"the trial was {KINDS[type(trial)]}")
        if price.amount < 0:
            raise RuntimeFault(stmt.line, "price below zero", f"plan `{plan.name}` at {price}")
        if trial is not None and trial.length < 0:
            raise RuntimeFault(stmt.line, "trial below zero",
                               f"plan `{plan.name}` with trial {trial}")
        print(f"SHOWING Plan {plan.name} at {price}"
              + (f" with trial {trial}" if trial is not None else ""), file=self.out)

    def _plan_field(self, plan: PlanDecl, name: str, line: int):
        for f in plan.fields:
            if f.name == name:
                return self._eval(f.value, {})
        raise InternalError(line, f"plan `{plan.name}` has no `{name}`")

    # -- expressions ---------------------------------------------------------

    def _eval(self, expr, env: dict):
        self.steps += 1
        if self.steps > MAX_STEPS:
            raise RuntimeFault(expr.line, "too many steps", f"the limit is {MAX_STEPS:,}")
        return self._EVAL[type(expr)](self, expr, env)

    def _duration(self, expr: DurationLit, env: dict) -> DurationVal:
        months, days = MONTHS_AND_DAYS[expr.unit]
        return DurationVal(expr.amount * months, expr.amount * days,
                           f"{expr.amount} {expr.unit}{'' if expr.amount == 1 else 's'}")

    def _money(self, expr: MoneyLit, env: dict) -> MoneyVal:
        amount = round_money(Decimal(expr.amount), expr.currency)
        if amount != Decimal(expr.amount):
            raise InternalError(expr.line, f"{expr.amount} {expr.currency} cannot be paid")
        return MoneyVal(amount, expr.currency)

    def _percent(self, expr: PercentLit, env: dict) -> PercentVal:
        if Decimal(expr.value) > 100:
            raise InternalError(expr.line, f"a percent of {expr.value}")
        return PercentVal(Decimal(expr.value))

    def _ident(self, expr: Ident, env: dict):
        if expr.name not in env:
            raise InternalError(expr.line, f"no value for `{expr.name}`")
        return env[expr.name]

    def _field(self, expr: FieldAccess, env: dict):
        target = expr.target
        if isinstance(target, Ident) and target.name not in env and target.name in self.plans:
            return self._plan_field(self.plans[target.name], expr.field_name, expr.line)
        value = self._eval(target, env)
        if isinstance(value, RecordVal):
            for name, content in value.fields:
                if name == expr.field_name:
                    return content
        raise InternalError(expr.line, f"no field `{expr.field_name}` on "
                                       f"{KINDS[type(value)]}")

    def _record(self, expr: RecordExpr, env: dict) -> RecordVal:
        # Evaluated in the order written, stored in the order declared.
        given = {name: self._eval(value, env) for name, value in expr.fields}
        decl = self.records.get(expr.name)
        if decl is None or {f.name for f in decl.fields} != set(given):
            raise InternalError(expr.line, f"record `{expr.name}` with other fields")
        return RecordVal(expr.name, tuple((f.name, given[f.name]) for f in decl.fields))

    def _call(self, expr: Call, env: dict):
        fn = self.fns.get(expr.callee)
        if fn is None or len(fn.params) != len(expr.args):
            raise InternalError(expr.line, f"no function `{expr.callee}` with "
                                           f"{len(expr.args)} arguments")
        args = [self._eval(a, env) for a in expr.args]
        self.calls += 1
        if self.calls > MAX_CALLS:
            raise RuntimeFault(expr.line, "too many nested calls",
                               f"the limit is {MAX_CALLS:,}")
        # The body sees its parameters and nothing of the caller.
        value = self._exec_block(fn.body, {p.name: a for p, a in zip(fn.params, args)})
        self.calls -= 1
        if value is NO_RETURN:
            raise InternalError(fn.line, f"function `{fn.name}` ended without `return`")
        return value

    # -- operators -----------------------------------------------------------

    def _unary(self, expr: UnaryOp, env: dict):
        value = self._eval(expr.operand, env)
        kind = KINDS[type(value)]
        if expr.op == "-" and kind in NUMBERS:
            return -value
        if expr.op == "!" and kind == "bool":
            return not value
        raise InternalError(expr.line, f"`{expr.op}` on {kind}")

    def _split(self, expr: SplitExpr, env: dict) -> MoneyVal:
        left = self._eval(expr.left, env)
        right = self._eval(expr.right, env)
        if not isinstance(left, MoneyVal) or not isinstance(right, PercentVal):
            raise InternalError(expr.line, f"`split` on {KINDS[type(left)]} and "
                                           f"{KINDS[type(right)]}")
        return self._payable(left.amount * (100 - right.value) / 100, left.currency, expr.line)

    def _binop(self, expr: BinOp, env: dict):
        op = expr.op
        if op in ("&&", "||"):
            if self._truth(expr.left, env) is (op == "||"):
                return op == "||"                   # the right side is not evaluated
            return self._truth(expr.right, env)

        l = self._eval(expr.left, env)
        r = self._eval(expr.right, env)
        lk, rk = KINDS[type(l)], KINDS[type(r)]
        numbers = lk in NUMBERS and rk in NUMBERS

        if op in ("==", "!=", "<", "<=", ">", ">="):
            fits = numbers or (lk == rk and _same_shape(l, r))
            if not fits or op not in ("==", "!=") and not (numbers or lk in ("money", "duration")):
                raise InternalError(expr.line, f"`{op}` on {_describe(l)} and {_describe(r)}")
            if op == "==": return l == r
            if op == "!=": return l != r
            if lk == "money":
                l, r = l.amount, r.amount
            elif lk == "duration":
                l, r = l.length, r.length
            if op == "<":  return l < r
            if op == "<=": return l <= r
            if op == ">":  return l > r
            return l >= r

        if numbers:
            if op == "+": value = l + r
            elif op == "-": value = l - r
            elif op == "*": value = l * r
            else: value = self._divided(Decimal(l), r, expr.line)
            return self._limited(value, expr.line)

        if lk == "money" and rk == "money" and op in ("+", "-") and l.currency == r.currency:
            return self._payable(l.amount + r.amount if op == "+" else l.amount - r.amount,
                                 l.currency, expr.line)
        if lk == "money" and rk in NUMBERS and op in ("*", "/"):
            return self._payable(l.amount * r if op == "*" else
                                 self._divided(l.amount, r, expr.line), l.currency, expr.line)
        if lk in NUMBERS and rk == "money" and op == "*":
            return self._payable(l * r.amount, r.currency, expr.line)
        if lk == "duration" and rk == "duration" and op in ("+", "-"):
            sign = 1 if op == "+" else -1
            return DurationVal(self._limited(l.months + sign * r.months, expr.line),
                               self._limited(l.days + sign * r.days, expr.line))
        raise InternalError(expr.line, f"`{op}` on {_describe(l)} and {_describe(r)}")

    def _divided(self, value: Decimal, by, line: int) -> Decimal:
        if by == 0:
            raise RuntimeFault(line, "division by zero")
        return value / by

    def _limited(self, value, line: int):
        if abs(value) >= LIMIT:
            raise RuntimeFault(line, "number too large", "the limit is 15 digits")
        return value

    def _payable(self, amount: Decimal, currency: str, line: int) -> MoneyVal:
        return MoneyVal(round_money(self._limited(amount, line), currency), currency)

    _EVAL = {
        IntLit: lambda self, e, env: e.value,
        BoolLit: lambda self, e, env: e.value,
        StringLit: lambda self, e, env: e.value,
        # The source text goes straight into a Decimal, never through a float.
        DecLit: lambda self, e, env: Decimal(e.value),
        MoneyLit: _money, PercentLit: _percent, DurationLit: _duration, Ident: _ident,
        FieldAccess: _field, RecordExpr: _record, Call: _call,
        UnaryOp: _unary, SplitExpr: _split, BinOp: _binop,
    }


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def _same_shape(l, r) -> bool:
    """Two values of one kind that may be compared: money in one currency, and
    records of one name with the same currencies inside."""
    if isinstance(l, MoneyVal):
        return l.currency == r.currency
    if isinstance(l, RecordVal):
        return l.record == r.record and all(
            _same_shape(a, b) for (_, a), (_, b) in zip(l.fields, r.fields))
    return True


def _describe(value) -> str:
    if isinstance(value, MoneyVal):
        return f"money({value.currency})"
    if isinstance(value, RecordVal):
        return value.record
    return KINDS[type(value)]
