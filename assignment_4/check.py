"""Executable checks for the shipping calculator's published specification."""

import csv
import importlib
import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path


HERE = Path(__file__).resolve().parent
FIELDS = ("order_id", "customer", "governorate", "weight_kg", "order_total_egp")


class ShippingChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shipping = importlib.import_module("shipping")

    def test_examples_and_boundary_values(self):
        cases = (
            ("Cairo", "2.0", "300.00", "50.00"),
            ("Giza", "2.01", "300.00", "60.00"),
            ("Giza", "3.01", "300.00", "70.00"),
            ("Alexandria", "2.0", "1500.00", "0.00"),
            ("  gIzA  ", "1", "200.00", "50.00"),
            ("Cairo", "1", "1499.99", "50.00"),
            ("Cairo", "2.00000000000000000001", "300.00", "60.00"),
        )
        for governorate, weight, total, expected in cases:
            with self.subTest(governorate=governorate, weight=weight, total=total):
                result = self.shipping.calculate_shipping(
                    governorate, Decimal(weight), Decimal(total)
                )
                self.assertIsInstance(result, Decimal)
                self.assertEqual(result, Decimal(expected))

    def test_all_governorates(self):
        zones = {
            "50.00": ("Cairo", "Giza"),
            "65.00": (
                "Alexandria", "Qalyubia", "Sharqia", "Gharbia", "Dakahlia",
                "Beheira", "Monufia",
            ),
            "85.00": (
                "Aswan", "Luxor", "Qena", "Sohag", "Assiut", "Minya",
                "Red Sea", "Matrouh",
            ),
        }
        for expected, governorates in zones.items():
            for governorate in governorates:
                with self.subTest(governorate=governorate):
                    self.assertEqual(
                        self.shipping.calculate_shipping(
                            governorate, Decimal("1"), Decimal("100")
                        ),
                        Decimal(expected),
                    )

    def test_invalid_values_are_rejected_even_with_free_shipping(self):
        cases = (
            ("Atlantis", "1", "1500", "UNKNOWN_GOVERNORATE"),
            ("Cairo", "0", "1500", "INVALID_WEIGHT"),
            ("Cairo", "-1", "100", "INVALID_WEIGHT"),
            ("Cairo", "NaN", "100", "INVALID_WEIGHT"),
            ("Cairo", "1", "Infinity", "INVALID_ORDER_TOTAL"),
            ("Cairo", "1", "-1", "INVALID_ORDER_TOTAL"),
        )
        for governorate, weight, total, expected in cases:
            with self.subTest(code=expected, weight=weight, total=total):
                with self.assertRaisesRegex(ValueError, expected):
                    self.shipping.calculate_shipping(
                        governorate, Decimal(weight), Decimal(total)
                    )

    def test_command_handles_bom_and_bad_rows_without_stopping(self):
        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "orders.csv"
            with input_path.open("w", encoding="utf-8-sig", newline="") as file:
                writer = csv.writer(file)
                writer.writerow(FIELDS)
                writer.writerows(
                    [
                        ("1", "سارة", "Giza", "2.01", "300.00"),
                        ("2", "Ahmed", "Atlantis", "1", "200.00"),
                        ("3", "ليلى", "Cairo", "0", "1500.00"),
                        ("4", "Omar", "Cairo", "1", "1500.00"),
                        ("5", "Mariam", "Giza", "abc", "200.00"),
                        ("6", "Nadia", "Giza", "1", "abc"),
                    ]
                )
            result = subprocess.run(
                [sys.executable, str(HERE / "shipping.py"), str(input_path)],
                capture_output=True, text=True, encoding="utf-8",
            )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(
            result.stdout.splitlines(),
            [
                "1: 60.00 EGP",
                "2: ERROR UNKNOWN_GOVERNORATE",
                "3: ERROR INVALID_WEIGHT",
                "4: 0.00 EGP",
                "5: ERROR INVALID_WEIGHT",
                "6: ERROR INVALID_ORDER_TOTAL",
            ],
        )

    def test_missing_header_and_file_fail_with_error(self):
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / "missing.csv"
            malformed = Path(directory) / "malformed.csv"
            malformed.write_text("order_id,customer\n1,Ahmed\n", encoding="utf-8")
            for path in (missing, malformed):
                with self.subTest(path=path):
                    result = subprocess.run(
                        [sys.executable, str(HERE / "shipping.py"), str(path)],
                        capture_output=True, text=True, encoding="utf-8",
                    )
                    self.assertEqual(result.returncode, 1)
                    self.assertIn("Error:", result.stderr)

    def test_large_weight_does_not_lose_money_precision(self):
        fee = self.shipping.calculate_shipping(
            "Cairo", Decimal("10000000000000000000000000001"), Decimal("100")
        )
        self.assertEqual(fee, Decimal("100000000000000000000000000040.00"))

    def test_duplicate_csv_headers_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "orders.csv"
            path.write_text(
                "order_id,customer,governorate,weight_kg,weight_kg,order_total_egp\n"
                "1,Ahmed,Cairo,2.01,2.0,100\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                [sys.executable, str(HERE / "shipping.py"), str(path)],
                capture_output=True, text=True, encoding="utf-8",
            )
        self.assertEqual(result.returncode, 1)
        self.assertIn("duplicate headers", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_malformed_quoted_csv_is_reported_as_file_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "orders.csv"
            path.write_text(
                "order_id,customer,governorate,weight_kg,order_total_egp\n"
                '1,"Mariam,Cairo,1,100\n',
                encoding="utf-8",
            )
            result = subprocess.run(
                [sys.executable, str(HERE / "shipping.py"), str(path)],
                capture_output=True, text=True, encoding="utf-8",
            )
        self.assertEqual(result.returncode, 1)
        self.assertIn("Error:", result.stderr)

    def _run_csv(self, text):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "orders.csv"
            path.write_text(text, encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(HERE / "shipping.py"), str(path)],
                capture_output=True, text=True, encoding="utf-8",
            )

    def test_overflowing_weight_is_a_row_error_not_a_crash(self):
        with self.assertRaisesRegex(ValueError, "INVALID_WEIGHT"):
            self.shipping.calculate_shipping(
                "Cairo", Decimal("1E+1000000"), Decimal("100")
            )
        result = self._run_csv(
            ",".join(FIELDS) + "\n"
            "1,A,Cairo,1E+1000000,100\n"
            "2,B,Giza,1,100\n"
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(
            result.stdout.splitlines(),
            ["1: ERROR INVALID_WEIGHT", "2: 50.00 EGP"],
        )
        self.assertNotIn("Traceback", result.stderr)

    def test_file_error_after_valid_rows_prints_no_results(self):
        result = self._run_csv(
            ",".join(FIELDS) + "\n"
            "1,A,Cairo,1,100\n"
            '2,"B,Cairo,1,100\n'
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("Error:", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_command_checks_governorate_before_weight(self):
        result = self._run_csv(",".join(FIELDS) + "\n1,A,Atlantis,abc,100\n")
        self.assertEqual(result.stdout.splitlines(), ["1: ERROR UNKNOWN_GOVERNORATE"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
