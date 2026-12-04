# Nool shipping fee calculator

## Purpose and interface

Calculate shipping fees for synthetic Nool orders in Egyptian pounds (EGP).
The command `python assignment_4/shipping.py assignment_4/orders.csv` reads a
UTF-8 CSV with headers `order_id,customer,governorate,weight_kg,order_total_egp`
and prints one line per order: `<order_id>: <fee> EGP` or
`<order_id>: ERROR <code>`. Fee amounts have two decimal places. It accepts a
UTF-8 BOM. The customer field is not used in the calculation.

The command processes the remaining orders after a bad row and exits with code
1 if any row fails. It exits with code 0 when all rows are valid. Missing or
invalid files and missing required headers are reported to stderr and exit 1.

## Rules

- Ignore governorate name case and surrounding whitespace.
- Cairo and Giza: 50 EGP; Alexandria, Qalyubia, Sharqia, Gharbia, Dakahlia,
  Beheira and Monufia: 65 EGP; Aswan, Luxor, Qena, Sohag, Assiut, Minya,
  Red Sea and Matrouh: 85 EGP. Anything else is `UNKNOWN_GOVERNORATE`.
- The base fee covers up to 2 kg. Each additional kg or fraction costs 10 EGP.
- An order total of 1,500.00 EGP or more makes shipping free.
- Weight must be a finite number greater than zero; otherwise `INVALID_WEIGHT`.
  The order total must be finite and nonnegative; otherwise `INVALID_ORDER_TOTAL`.
- Validate the governorate and weight before applying free shipping; a bad
  order does not become valid because its total reaches the threshold.
- Use `Decimal`, not floating-point arithmetic, for weight, total, and fee.

## Edge cases and checks

| Governorate | Weight | Order total | Expected |
|---|---:|---:|---|
| Cairo | 2.0 | 300.00 | 50.00 EGP |
| Giza | 2.01 | 300.00 | 60.00 EGP |
| Giza | 3.01 | 300.00 | 70.00 EGP |
| Alexandria | 2.0 | 1500.00 | 0.00 EGP |
| `  gIzA  ` | 1 | 200.00 | 50.00 EGP |
| Atlantis | 1 | 200.00 | `UNKNOWN_GOVERNORATE` |
| Cairo | 0 | 200.00 | `INVALID_WEIGHT` |
| Cairo | 1 | 1499.99 | 50.00 EGP |
| Cairo | 2.00000000000000000001 | 300.00 | 60.00 EGP |
