# Assignment 4: Copilot-Built Minutes Drafting Module

This end-to-end Python module was developed with GitHub Copilot and reviewed
against the AI Program use-case brief in Assignment 2. It turns structured,
anonymized meeting notes into a Markdown minutes draft and flags missing
decisions or action owners for human review.

## What it does

- Reads UTF-8 JSON meeting notes and validates their structure and ISO dates.
- Renders Arabic or English headings while preserving the supplied note text.
- Flags topics without decisions and actions without a responsible role-holder.
- Writes a Markdown draft with a review checklist.
- Runs locally using only the Python standard library; it makes no API calls.

The renderer formats supplied notes; it does not summarize, translate, infer
decisions, or generate facts. It is a safe prototype for the brief's human-led
workflow, not a connection to Microsoft 365 Copilot or another tenant service.

## Setup and run

From the repository root:

```powershell
.\.venv\Scripts\python.exe .\assignment_4\assignment_4.py `
  --input .\assignment_4\sample_minutes.json
```

By default, the output is `sample_minutes.md` beside the input file. Select
English labels or another output path with:

```powershell
.\.venv\Scripts\python.exe .\assignment_4\assignment_4.py `
  --input .\assignment_4\sample_minutes.json `
  --output .\assignment_4\sample_minutes_en.md `
  --language en
```

Run the focused tests:

```powershell
.\.venv\Scripts\python.exe -m unittest discover `
  -s .\assignment_4 -p "test_*.py" -v
```

## Input format

Each topic has a title, a decision (use an empty string when not recorded), and
zero or more actions. An action has a description, an `owner_role` (empty when
not recorded), and an optional deadline. Dates use `YYYY-MM-DD`. Use role
labels or approved placeholders, not personal or confidential details.

```json
{
  "meeting_title": "Program council",
  "meeting_date": "2027-02-02",
  "agenda": [
    {
      "topic": "Lab planning",
      "decision": "Review the equipment list.",
      "actions": [
        {
          "description": "Prepare the list.",
          "owner_role": "Lab coordinator",
          "deadline": "2027-02-20"
        }
      ]
    }
  ]
}
```

## Written technical critique

### What works well

- **Traceability:** decisions and actions in the output come directly from the
  JSON input. This avoids presenting model-invented content as an official
  decision.
- **Useful checks:** missing decisions and action owners are visible in both
  the draft and CLI output, while still allowing an incomplete meeting record
  to be prepared for review.
- **Small, inspectable pipeline:** parsing, validation, checks, rendering, and
  command-line handling are separate functions. The module needs no extra
  packages, credentials, or network access.
- **Human accountability:** the output is explicitly a draft and includes
  checks before approval; the named human author and signatory remain
  responsible.

### Limitations and risks

- This version does **not** use generative AI. It formats structured records;
  staff must first turn their notes into JSON. It therefore does not yet deliver
  the brief's intended AI-assisted restructuring of free-form notes.
- Presence checks cannot determine whether a decision is accurate, whether an
  assigned role is authorized, or whether the notes contain personal or
  confidential data. A clean run is not approval to circulate a document.
- The renderer does not implement institutional templates, a controlled
  glossary, bilingual translation, document versioning, or integration with
  Microsoft 365.
- Markdown is a review artifact, not a signed or approved institutional record.
  The existing faculty review and signature process is still required.

### Recommended next iteration

Before any AI integration, university IT and the data protection officer must
confirm the approved tenant tool, its data-processing location, and the
permitted input categories. Never send the red-line data listed in Assignment
2, and do not route notes through public chatbots or external APIs. If approval
is obtained, add a provider-specific adapter behind an explicit configuration,
retain the deterministic validator, and evaluate against the pilot's four
meeting cycles. Measure drafting time against the manual baseline, compare
dean-review corrections, and stop on any data incident.

## Data handling

Use anonymized, role-based notes only. This local tool cannot detect or remove
personal data, and local execution does not itself guarantee that the input is
appropriate. The example uses fictional content. Never commit real minutes,
secrets, student/staff records, or confidential governance material.
