"""Generate a reproducible synthetic Nool shipping dataset."""

import csv
import random
from pathlib import Path


OUTPUT = Path(__file__).with_name("orders.csv")
FIELDS = ("order_id", "customer", "governorate", "weight_kg", "order_total_egp")


def main() -> None:
    random_generator = random.Random(20261204)
    rows = [
        ("ORD001", "Ahmed", "Cairo", "2.0", "300.00"),
        ("ORD002", "سارة", "Giza", "2.01", "300.00"),
        ("ORD003", "Mariam", "Alexandria", "2.0", "1500.00"),
        ("ORD004", "عمر", "  gIzA  ", "1", "200.00"),
        ("ORD005", "Nour", "Atlantis", "1", "200.00"),
        ("ORD006", "فاطمة", "Cairo", "0", "200.00"),
        ("ORD007", "Mahmoud", "Giza", "3.01", "300.00"),
        ("ORD008", "نور", "Cairo", "1", "1499.99"),
    ]
    names = (
        "Salma", "Youssef", "Mohamed", "Mona", "Hassan", "Aya",
        "مريم", "آدم", "خالد", "عبدالله", "منة", "ياسمين",
    )
    governorates = (
        "Cairo", "Giza", "Alexandria", "Qalyubia", "Sharqia", "Gharbia",
        "Dakahlia", "Beheira", "Monufia", "Aswan", "Luxor", "Qena",
        "Sohag", "Assiut", "Minya", "Red Sea", "Matrouh",
    )
    for order_number in range(9, 25):
        rows.append(
            (
                f"ORD{order_number:03d}",
                random_generator.choice(names),
                random_generator.choice(governorates),
                random_generator.choice(("0.5", "1.25", "2.0", "2.5", "4.01")),
                random_generator.choice(
                    ("250.00", "499.99", "799.00", "1499.99", "1500.00", "1950.00")
                ),
            )
        )
    with OUTPUT.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows(rows)
    print(f"Wrote {len(rows)} synthetic orders to {OUTPUT}")


if __name__ == "__main__":
    main()
