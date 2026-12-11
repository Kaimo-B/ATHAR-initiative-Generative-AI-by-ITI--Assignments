# Assignment 5: Pydantic-validated LLM query pipeline

Build a small, composable query pipeline that validates user input, manages a
model context budget, and parses model output into a Pydantic model. The
reference implementation uses only the standard library plus Pydantic 2.

## Setup and run

From the repository root:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\assignment_5\requirements.txt
.\.venv\Scripts\python.exe .\assignment_5\assignment_5.py
.\.venv\Scripts\python.exe -m unittest discover -s .\assignment_5 -p "test_*.py"
```

The command uses a local `DemoChatModel` so it runs without a key or network
access. It is a stand-in, not a generative model. Replace it with an adapter for
the provider and model of your choice; keep that provider code outside the
pipeline and have it implement the same `complete` interface.

See [SPEC.md](SPEC.md) for requirements, pipeline stages, and expected behavior.

## Learning objectives

- Separate validated inputs, prompt construction, model invocation, and output
  parsing into composable stages.
- Validate both incoming data and structured model output with Pydantic.
- Reserve output capacity and reject prompts that exceed the configured
  context-window budget rather than silently truncating context.
- Test the pipeline without a live model or credentials.
