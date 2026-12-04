# Week 4: Nool shipping fee calculator

This Python 3.11+ module calculates shipping fees from synthetic orders. It
uses only the standard library. See [SPEC.md](SPEC.md) for the rates, validation
rules, output format, and example checks.

## Run from the repository root

```powershell
py -3.14 .\assignment_4\make_data.py
py -3.14 .\assignment_4\shipping.py .\assignment_4\orders.csv
py -3.14 .\assignment_4\check.py
```

Replace `py -3.14` with another Python 3.11+ interpreter if needed. The data
generator overwrites `orders.csv` with the same 24 synthetic rows each run.
It uses fictional Egyptian-style first names and governorates; `Atlantis` is
deliberately included as an invalid governorate.
The sample deliberately contains an unknown governorate and a zero weight, so
the shipping command prints two errors and exits with code 1. This is expected:
it continues processing all the other rows. For an all-valid file, it exits 0.

The CSV columns are `order_id`, `customer`, `governorate`, `weight_kg`, and
`order_total_egp`. The command accepts UTF-8 with or without a BOM and takes a
file path rather than relying on a fixed working directory. File and header
errors go to stderr; individual invalid orders are reported in the output.

## Review history and outstanding individual work

- `777d22a`: specification, synthetic data and checks, before the calculator.
- `9fe1d32`: initial Copilot-generated calculator.
- `275df6a`: corrections and three additional regression checks, added after
  the user approved changing the checks.

The specification and initial checks were drafted with Copilot, not written
independently by the student. The personal review in [CRITIQUE.md](CRITIQUE.md)
and the complete prompt/mode record in [PROMPTS.md](PROMPTS.md) still need the
student's own work. Do not claim the required inline or Ask/Plan sessions took
place unless they actually did.
