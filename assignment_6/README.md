# Assignment 6: Minutes Drafter

A Streamlit application that turns rough meeting notes into a draft of formal minutes, in
Arabic or English. The user checks the draft, edits it and approves it before downloading.

It implements the use case proposed in Assignment 2, and reuses the cost analysis from
Assignment 3 and the validated pipeline from Assignment 5.

The Phase 1 Bridge Checklist is in [PHASE1_BRIDGE_CHECKLIST.md](PHASE1_BRIDGE_CHECKLIST.md).

## Two ways to run the model

Both options use the same code and the same Chat Completions format. `LLM_PROVIDER` in
`.env` selects one.

| | Option A: Groq (default) | Option B: OpenAI |
|---|---|---|
| `LLM_PROVIDER` | `groq` | `openai` |
| Model | `openai/gpt-oss-120b` | `gpt-6-luna` |
| Cost | Free plan, no payment card | Paid: $0.10 input and $0.50 output per million tokens |
| Main limit | Caps on tokens per minute and requests per day | Your credit |
| Suits | Coursework and demos | Regular use or long notes |

## Run it

From the repository root in PowerShell:

```powershell
.\.venv\Scripts\python.exe -m pip install -r .\assignment_6\requirements.txt
Copy-Item .\assignment_6\.env.example .\assignment_6\.env   # then fill in one option
cd .\assignment_6
..\.venv\Scripts\python.exe -m unittest                     # needs no key
..\.venv\Scripts\python.exe -m streamlit run app.py
```

Without a key the app runs in **demo mode**: it splits the sample notes with simple rules
and says so on screen. Demo mode shows the interface, not the quality of an LLM.

## How it works

```text
notes -> validate -> block personal data -> build prompt -> check size -> model
                                                                            |
download <- approve <- edit <- show warnings <- validate JSON (one repair) <-
```

| File | Purpose |
|---|---|
| `app.py` | Interface and session state |
| `pipeline.py` | Prompt, size limit, model call, parsing, one repair attempt |
| `models.py` | Groq/OpenAI adapter, offline demo model, token usage and cost |
| `schemas.py` | Pydantic models for the notes and the draft |
| `checks.py` | Checks before and after the model, in plain Python |
| `export.py` | Markdown output |
| `config.py` | Settings from `.env`, and prices |

## State handling

Streamlit reruns the whole script on every click, so state is kept deliberately:

- The model's draft is stored once and never changed. The user's edits live in widgets
  whose keys contain the draft number, so a new draft cannot inherit old edits.
- The approval box is tied to a hash of the text. Any edit after approval clears it.
- A failed request shows an error and keeps the previous draft.
- If the notes change after drafting, the page says the draft is out of date.

## Safeguards

- National IDs, Egyptian mobile numbers, emails and API keys stop the request before
  anything is sent. The app cannot recognise a person's name, and says so.
- The reviewer is shown topics with no decision, tasks with no owner, tasks given to a body
  instead of a role-holder, and numbers that are not in the notes.
- The download is locked until a named role confirms the check, and the file states that AI
  helped to draft it.

## Limits

- The checks can miss an invented decision that contains no number. Reading the draft
  against the notes is still necessary.
- The free plan limits tokens per minute and per day. Very long notes must be split.
- The cost is an estimate from the prices in `config.py`. It is zero on Groq's free plan.
- The app has no login. Run it locally, or add access control before publishing it, because
  every visitor would use up the owner's API allowance.

I built this with help from Claude.
