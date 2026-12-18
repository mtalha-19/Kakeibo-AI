from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


def to_cents(value) -> int:
    if isinstance(value, bool):
        raise ValueError("Amount must be a valid number")
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError("Amount must be a valid number")
    if not amount.is_finite():
        raise ValueError("Amount must be a finite number")
    quantized = amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if quantized != amount:
        raise ValueError("Amount may have at most 2 decimal places")
    return int(quantized * 100)


def from_cents(cents: int) -> float:
    return float((Decimal(cents) / Decimal(100)).quantize(Decimal("0.01")))
