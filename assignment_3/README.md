# Assignment 3: Chat Completion API with Token & Cost Analysis

This Python program demonstrates direct integration with OpenAI's Chat Completion API, implementing:

- **Direct API Integration**: Using OpenAI's chat completion endpoint with system instructions
- **Prompt Templates**: Reusable prompt structures with different use cases
- **Token Economics**: Automated token counting and usage tracking
- **Cost Analysis**: Real-time calculation of API call costs based on model pricing
- **API Key Validation**: Checks the key and selected model before prompting
- **Interactive Use Cases**: Custom prompts, code review, summarization, Q&A, and creative writing
- **Output Limit**: Configurable maximum generated tokens per request
- **Error Handling**: Reports authentication, model access, rate-limit, and API errors

## Setup

From the repository root, open the VS Code PowerShell terminal and run:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\assignment_3\requirements.txt
if (-not (Test-Path .\assignment_3\.env)) { Copy-Item .\assignment_3\.env.example .\assignment_3\.env }
.\.venv\Scripts\python.exe .\assignment_3\assignment_3.py
```

## Configuration

Copy `.env.example` to `.env` and set the following values:

```
OPENAI_API_KEY=your-api-key
OPENAI_MODEL=gpt-6-luna
MAX_OUTPUT_TOKENS=1024
```

`MAX_OUTPUT_TOKENS` must be a positive integer. The default is 1024 generated tokens per request; the configured value cannot exceed the selected model's maximum (128,000 for GPT-6 Luna).

The program validates the API key by checking access to the configured model before it asks for a prompt. This check does not create a completion.

**Important**: Keep `.env` private. `.env` and `.venv` are ignored by Git. Never put a real key in `.env.example` or commit it.

### Model and pricing

The default model is `gpt-6-luna`. The script calculates cost from the API-reported input and output token counts. Rates below are USD per 1 million tokens:

- `gpt-6-luna`: $0.10 input, $0.01 cached input, $0.50 output
- `gpt-4o`: $2.50 input, $1.25 cached input, $10.00 output
- `gpt-4o-mini`: $0.15 input, $0.075 cached input, $0.60 output

Pricing source: [GPT-6 Luna](https://developers.openai.com/api/docs/models/gpt-6-luna), [GPT-4o](https://developers.openai.com/api/docs/models/gpt-4o), and [GPT-4o mini](https://developers.openai.com/api/docs/models/gpt-4o-mini). Update `OPENAI_MODEL` in `.env` to switch between models with configured pricing.

## Running the Program

```powershell
# Using virtual environment
.\.venv\Scripts\python.exe .\assignment_3\assignment_3.py

# Or activate and run
.\.venv\Scripts\Activate.ps1
python .\assignment_3\assignment_3.py
```

## Features

### Token Counting
- Reports actual input, cached input, output, and total tokens returned by the API
- Tracks cumulative token usage for the current run

### Cost Calculation
- Calculates input and output costs separately using the configured model rates
- Includes cached-input pricing when the API reports cached tokens
- Applies GPT-6 Luna long-context pricing for prompts over 272,000 input tokens
- Prints per-request and session totals

### Prompt Templates
- **Custom Prompt**: Enter any prompt
- **Code Review**: Analyze Python code for best practices
- **Content Summarization**: Summarize articles or documents
- **Question Answering**: Answer questions based on context
- **Creative Writing**: Generate creative content with specific style

For multi-line prompts or text, type `END` on a line by itself to submit.

## Example Output

```
Chat Completion API - Token & Cost Analysis
============================================

Model: gpt-6-luna
Maximum output tokens: 1,024

Prompt Template: Code Review
System: You are an expert Python code reviewer...

User Message: Review this code...

Response:
[AI response content]

Token Usage:
  Input tokens: 142
  Output tokens: 287
  Total tokens: 429

Cost Analysis:
  Input cost (total): $0.00001420
  Cached input part: $0.00000000
  Output cost: $0.00014350
  Total this request: $0.00015770
  Session total: $0.00015770
```

## Troubleshooting

### "Error: set OPENAI_API_KEY in .env"
- Ensure `.env` file exists and is in the same directory as `assignment_3.py`
- Verify that `OPENAI_API_KEY` is set with a valid API key
- Check that the file is not corrupted or malformed

### "Error: Invalid API key provided"
- Verify your API key is correct at https://platform.openai.com/api-keys
- Ensure there are no extra spaces or line breaks around the key
- Check that your API account has credits and is not restricted

### "Error: Rate limit exceeded"
- OpenAI has usage limits based on your plan
- Wait a few moments before retrying
- Consider upgrading your account for higher limits

### "Error: Model not found"
- Verify that the model specified in `.env` is available
- Check https://platform.openai.com/docs/models for available models
- Some models may require additional account access

## Token Economics Reference

Tokens are roughly 4 characters or 1 word on average:
- 100 words ≈ 75 tokens
- 1,000 tokens ≈ 750 words

Pricing changes with model updates. For current pricing, visit:
https://openai.com/pricing

## Learning Objectives

By completing this assignment, you will understand:
- How to make direct API calls to generative AI services
- Token-based pricing models and cost optimization
- System instructions and prompt engineering
- API key and API error handling
- Real-time monitoring of AI service usage
