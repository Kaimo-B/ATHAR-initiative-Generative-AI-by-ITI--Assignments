# Phase 1 Bridge Checklist

This checklist is based on the topics of Assignments 1 to 6. **It is not the program's
official form.** If ITI provides one, copy the evidence below into it.

## Part A: Evidence

Test results are from 25 December 2026.

| # | Skill | Evidence | Status |
|---|---|---|---|
| 1 | Call a REST API and parse JSON | `assignment_1/assignment_1.py` | Code present; rerun it once |
| 2 | Keep keys out of the code and Git | `.env.example` files; `.env` in `.gitignore` | Done |
| 3 | Choose a use case and assess its risks | `assignment_2/` brief (Word and PDF) | Done |
| 4 | Call a chat model and calculate its cost | `assignment_3/` | 5 of 7 tests passed; the other 2 need internet access, so rerun them |
| 5 | Write a specification and tests, then review AI-generated code | `assignment_4/` | 11 of 11 tests passed; **the written critique is not finished** |
| 6 | Validate model input and output with a schema | `assignment_5/` | 16 of 16 tests passed |
| 7 | Build a full application with an interface | `assignment_6/app.py` | 20 of 20 tests passed |
| 8 | Handle state across reruns | `assignment_6/README.md`, "State handling" | Done; covered by tests |
| 9 | Handle errors, timeouts and limits | `assignment_6/models.py`, `pipeline.py` | Done; covered by tests |
| 10 | Protect data and keep a human in control | `assignment_6/checks.py`; approval step | Done; covered by tests |

## Part B: Still to do before Phase 2

- [ ] Run Assignment 6 with an API key (Option A or B) on both sample notes, and record the result below.
- [ ] Rerun Assignments 1 and 3 with internet access.
- [ ] Finish sections 1, 2 and 4 of `assignment_4/CRITIQUE.md` in my own words.
- [ ] Complete the prompt log in `assignment_4/PROMPTS.md`.

| Live run | Date | Tokens in / out | Cost | What I had to correct |
|---|---|---|---|---|
| Arabic sample | | | | |
| English sample | | | | |

## Part C: Self-assessment

Tick a line only if I can explain it without looking at the code.

- [ ] Why Streamlit reruns the script, and what `st.session_state` keeps.
- [ ] Why the approval box is tied to a hash of the text.
- [ ] Why the model's JSON is validated even when the prompt includes the schema.
- [ ] What the size check does, and why it runs before the model call.
- [ ] How input, cached input and output tokens each affect the cost.
- [ ] Why personal data is blocked in code and not only by the prompt.
- [ ] What a tool call is, and who executes it. (This leads into Phase 2.)
