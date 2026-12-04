# Personal technical critique

- Initial generated module: `9fe1d32`.
- Correction and approved regression checks: `275df6a`.
- The original specification and checks were drafted with Copilot, rather than
  written independently by the student.
- After implementation started, three regression checks were added to
  `check.py` with the user's approval: they cover duplicate headers, malformed
  CSV quoting, and large-weight precision. `SPEC.md` was not changed.
- Three additional checks and calculator changes are recorded with this update.
  Their author is not recorded here.

## 1. What Copilot got right

Write at least two observations in your own words. For each, include the test
or command you ran and what it showed.

## 2. What Copilot got wrong

Write at least three concrete findings in your own words, including at least one
wrong result that looks plausible. For each, identify the code and commit,
input, expected and actual output, how you found it, and why it matters to Nool.

## 3. What you had to change

The following is a factual change record, not a substitute for your own review.
The changes in `275df6a` were made by Copilot; the three later changes are
recorded in the same commit as this change record.

| Change | Before | Check |
|---|---|---|
| Increase Decimal calculation precision (`275df6a`) | A very large weight produced an incorrectly rounded fee. | `test_large_weight_does_not_lose_money_precision` |
| Reject duplicate CSV headers (`275df6a`) | Two weight columns could produce a fee using only the last value. | `test_duplicate_csv_headers_are_rejected` |
| Use strict CSV parsing (`275df6a`) | An unclosed quote could be reported as an invalid weight instead of a file error. | `test_malformed_quoted_csv_is_reported_as_file_error` |
| Report Decimal overflow as an invalid weight (this update) | For `1E+1000000` kg and EGP 100, the previous committed version crashed with a traceback. | `test_overflowing_weight_is_a_row_error_not_a_crash` |
| Read the CSV before printing results (this update) | A later malformed quote could leave a fee from an earlier row printed before the file error. | `test_file_error_after_valid_rows_prints_no_results` |
| Check the governorate before converting numeric fields (this update) | For `Atlantis` with weight `abc`, the previous version reported `INVALID_WEIGHT` rather than `UNKNOWN_GOVERNORATE`. | `test_command_checks_governorate_before_weight` |

The overflow input is an artificial stress case, not a realistic parcel.
The current code treats an unrepresentable fee as `INVALID_WEIGHT`; this is an
implementation choice, not a maximum weight specified in `SPEC.md`.

The three latest checks were added after implementation started, in
addition to the three checks committed in `275df6a`. On Python 3.14,
`py -3.14 .\assignment_4\check.py` passed all 11 checks against the current
working tree. Identify who made these later changes in your review.

## 4. Reflection

In 3–5 lines, explain where you would and would not trust Copilot next time,
and suggest one line to add to the specification or rules file.
