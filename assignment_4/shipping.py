"""Calculate shipping fees for Nool orders."""

import argparse
import csv
import sys
from decimal import (
    Decimal, InvalidOperation, Overflow, ROUND_CEILING, localcontext
)
from pathlib import Path


ZONE_FEES = {
    **dict.fromkeys(("cairo", "giza"), Decimal("50.00")),
    **dict.fromkeys(
        ("alexandria", "qalyubia", "sharqia", "gharbia", "dakahlia",
         "beheira", "monufia"),
        Decimal("65.00"),
    ),
    **dict.fromkeys(
        ("aswan", "luxor", "qena", "sohag", "assiut", "minya",
         "red sea", "matrouh"),
        Decimal("85.00"),
    ),
}
REQUIRED_FIELDS = {
    "order_id", "customer", "governorate", "weight_kg", "order_total_egp"
}


def calculate_shipping(
    governorate: str, weight_kg: Decimal, order_total: Decimal
) -> Decimal:
    """Return a fee in EGP, or raise ValueError with a specified error code."""
    base_fee = _base_fee(governorate)
    if not weight_kg.is_finite() or weight_kg <= 0:
        raise ValueError("INVALID_WEIGHT")
    if not order_total.is_finite() or order_total < 0:
        raise ValueError("INVALID_ORDER_TOTAL")
    if order_total >= Decimal("1500.00"):
        return Decimal("0.00")

    try:
        with localcontext() as context:
            context.prec = max(context.prec, weight_kg.adjusted() + 4)
            extra_kg = max(
                Decimal(0), weight_kg.to_integral_value(rounding=ROUND_CEILING) - 2
            )
            return base_fee + extra_kg * Decimal("10.00")
    except Overflow as error:
        # A weight so large that its fee cannot be represented is not a usable
        # weight; report it as a row error instead of crashing the whole run.
        raise ValueError("INVALID_WEIGHT") from error


def _base_fee(governorate: str) -> Decimal:
    base_fee = ZONE_FEES.get(governorate.strip().casefold())
    if base_fee is None:
        raise ValueError("UNKNOWN_GOVERNORATE")
    return base_fee


def _decimal_field(value: str | None, error_code: str) -> Decimal:
    try:
        return Decimal(value)
    except (InvalidOperation, TypeError, ValueError) as error:
        raise ValueError(error_code) from error


def process_orders(path: Path) -> int:
    """Print a result per order, continuing after invalid rows."""
    errors = False
    try:
        with path.open(encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file, strict=True)
            if reader.fieldnames is None or not REQUIRED_FIELDS.issubset(reader.fieldnames):
                raise ValueError("CSV is missing required headers.")
            if len(reader.fieldnames) != len(set(reader.fieldnames)):
                raise ValueError("CSV contains duplicate headers.")
            # Read the whole file first, so a file-level error (such as broken
            # quoting) is reported without printing results for earlier rows.
            rows = list(reader)
    except (OSError, UnicodeError, csv.Error, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    for row in rows:
        order_id = row["order_id"] or "[missing order_id]"
        try:
            # Same order as calculate_shipping: governorate, weight, total.
            _base_fee(row["governorate"] or "")
            weight = _decimal_field(row["weight_kg"], "INVALID_WEIGHT")
            total = _decimal_field(row["order_total_egp"], "INVALID_ORDER_TOTAL")
            fee = calculate_shipping(row["governorate"] or "", weight, total)
        except ValueError as error:
            print(f"{order_id}: ERROR {error}")
            errors = True
        else:
            print(f"{order_id}: {fee:.2f} EGP")
    return 1 if errors else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Calculate shipping fees for CSV orders.")
    parser.add_argument("orders", type=Path, help="Path to orders CSV file")
    args = parser.parse_args(argv)
    return process_orders(args.orders)


if __name__ == "__main__":
    raise SystemExit(main())
