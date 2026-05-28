from decimal import Decimal, ROUND_HALF_UP

ZERO = Decimal("0")
SIX_DECIMALS = Decimal("0.000001")


def quantize_amount(value: Decimal) -> Decimal:
    return value.quantize(SIX_DECIMALS, rounding=ROUND_HALF_UP)
