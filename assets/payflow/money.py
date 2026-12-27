"""
What PayFlow knows about money and numbers, in one place.

The lexer takes its currency keywords from MINOR_UNITS, the type checker the
number of decimals a price may have, and the interpreter its rounding.  A new
currency is one line in this table.
"""

from decimal import Context, Decimal, ROUND_HALF_EVEN

# currency code -> digits after the decimal point
MINOR_UNITS = {
    "USD": 2,
    "EUR": 2,
    "TRY": 2,
    "GBP": 2,
    "JPY": 0,
}

# Every calculation runs in this context and not in the one the host happens
# to have.  Python keeps a decimal context per thread, so without this the same
# program could give other digits when it is run from a worker thread.
CONTEXT = Context(prec=50, rounding=ROUND_HALF_EVEN)

# No number may reach this size.  It is far above any price and keeps results
# well inside the 50 digits above.
LIMIT = 10 ** 15


def round_money(amount: Decimal, currency: str) -> Decimal:
    """`amount` in the smallest unit of the currency, with banker's rounding
    (half to even).  This is `round_c` of the specification, section 4.1."""
    step = Decimal(1).scaleb(-MINOR_UNITS[currency])
    rounded = amount.quantize(step, rounding=ROUND_HALF_EVEN, context=CONTEXT)
    return rounded if rounded else abs(rounded)     # a price is never "-0.00"
