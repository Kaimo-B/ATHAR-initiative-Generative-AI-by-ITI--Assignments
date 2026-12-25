---
title: Digital Twin
colorFrom: blue
colorTo: gray
sdk: gradio
sdk_version: 6.34.0
python_version: 3.12.12
app_file: app.py
short_description: An agent loop with no framework, as my digital twin
---

# Assignment 7: Agent foundations

An agent loop written by hand, used to run a public digital twin. The model never
executes anything. It returns a tool name and JSON arguments, and the Python code
decides whether to run them.

**Public URL:** _add the Space link here after deploying_

## Where each requirement is met

| Requirement | Where |
|---|---|
| JSON schemas written by hand | `tools.py`: `GET_TIME_SCHEMA`, `CALCULATE_SCHEMA` |
| `DISPATCH` dict; an unknown name returns an error string | `tools.py`: `DISPATCH`, `execute_tool` |
| `calculate` without `eval`: `ast` and whitelisted operators | `tools.py`: `_evaluate` |
| While-loop, several tool calls per reply, message order | `agent.py`: `run_agent` |
| Stops after 8 iterations | `config.py`: `MAX_ITERATIONS` |
| Tool errors are caught and returned to the model | `tools.py`: `execute_tool` |
| Each step logs tool name, arguments and result | `agent.py`: `run_agent` |
| Twin prompt built from a bio file | `agent.py`: `twin_prompt`; `about_me.md` |
| Two twin tools with push notifications | `tools.py`: `record_user_details`, `record_unknown_question`, `push` |
| Split into modules | `config.py`, `tools.py`, `agent.py`, `app.py` |
| Gradio chat page | `app.py`: `gr.ChatInterface` |

## Two ways to run and deploy it

Both options use the same agent loop. `LLM_PROVIDER` selects the model, and the hardware
flavor is chosen when the Space is created.

| | Option A: free (default) | Option B: paid |
|---|---|---|
| `LLM_PROVIDER` | `groq` | `openai` |
| Model | `openai/gpt-oss-120b` on Groq's free plan | `gpt-6-luna` on OpenAI |
| Hugging Face account | Free, verified email, more than 30 days old | PRO |
| Space hardware | `zero-a10g` (ZeroGPU) | `cpu-basic` |
| Main limit | Caps on requests per day and tokens per minute | Your credit and the subscription |

The model and the hosting can be mixed, for example Groq on a PRO account.

## Run it locally

From the repository root in PowerShell:

```powershell
.\.venv\Scripts\python.exe -m pip install -r .\assignment_7\requirements.txt
Copy-Item .\assignment_7\.env.example .\assignment_7\.env   # then fill in one option
cd .\assignment_7
..\.venv\Scripts\python.exe -m unittest                     # needs no key
..\.venv\Scripts\python.exe agent.py "What time is it in Cairo, and what is 17 * 23?"
..\.venv\Scripts\python.exe app.py
```

The second-to-last command shows Parts 1 and 2: it prints each step, then the answer.

## Deploy to Hugging Face Spaces

As of December 2026, a Gradio Space on ordinary CPU hardware needs a paid plan, while a
free account can host up to two on ZeroGPU. `app.py` supports both. These commands are for
Option A. For Option B, change `zero-a10g` to `cpu-basic`. Replace `USERNAME`:

```powershell
cd .\assignment_7
..\.venv\Scripts\hf.exe auth login
..\.venv\Scripts\hf.exe repos create USERNAME/digital-twin --type space --space-sdk gradio --flavor zero-a10g --public
..\.venv\Scripts\hf.exe upload USERNAME/digital-twin . . --repo-type space --include "*.py" --include "about_me.md" --include "README.md" --include "requirements.txt"
```

The `--include` list keeps `.env` out of the upload.

Then open the Space, go to **Settings > Variables and secrets**, and add these as
**Secrets**:

- Option A: `GROQ_API_KEY`. Option B: `OPENAI_API_KEY`, plus `LLM_PROVIDER` set to `openai`.
- For notifications: either `NTFY_TOPIC`, or both `PUSHOVER_TOKEN` and `PUSHOVER_USER`.

Test the page in a private browser window before submitting the link.

## Design notes

- **Separate dispatch tables.** The public twin uses `TWIN_DISPATCH`, so it cannot run
  `calculate` or `get_time` even if a visitor persuades the model to ask for them.
- **Limits.** `calculate` caps the length of the expression, exponents and results, so
  `9**9**9` is refused rather than hanging the app. Chats are capped at 20 questions of
  1,500 characters each.
- **Cost of a public page.** With Option A, heavy use makes the twin ask visitors to try
  again later, and there is no charge. With Option B, every visitor spends the owner's
  credit, so set a monthly budget for the key in the OpenAI dashboard.
- **Visitors' data.** Names and emails go to the push service and to the Space's log. An
  ntfy topic can be read by anyone who knows its name, so use a long random one, or
  Pushover.

I built this with help from Claude.
