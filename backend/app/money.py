from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

CENT = Decimal("0.01")


def to_cents(amount: int | float | str | Decimal) -> int:
    try:
        dec = amount if isinstance(amount, Decimal) else Decimal(str(amount))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("Invalid monetary amount") from exc

    if not dec.is_finite():
        raise ValueError("Monetary amount must be finite")

    scaled = (dec * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    return int(scaled)


def from_cents(cents: int) -> float:
    return float((Decimal(cents) / 100).quantize(CENT, rounding=ROUND_HALF_UP))
