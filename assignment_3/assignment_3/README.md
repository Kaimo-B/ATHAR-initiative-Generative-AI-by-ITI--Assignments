# Assignment 3: Chat Completion API with Token & Cost Analysis

This Python program demonstrates direct integration with OpenAI's Chat Completion API, implementing:

- **Direct API Integration**: Using OpenAI's chat completion endpoint with system instructions
- **Prompt Templates**: Reusable prompt structures with different use cases
- **Token Economics**: Automated token counting and usage tracking
- **Cost Analysis**: Real-time calculation of API call costs based on model pricing
- **Streaming Responses**: Optional streaming for real-time output
- **Error Handling**: Comprehensive error management and retry logic

## Setup

From the repository root, open the VS Code PowerShell terminal and run:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\assignment_3\requirements.txt
if (-not (Test-Path .\assignment_3\.env)) { Copy-Item .\assignment_3\.env.example .\assignment_3\.env }
.\.venv\Scripts\python.exe .\assignment_3\assignment_3.py
```

## Configuration

The `.env.example` file contains a template for required environment variables:

```
OPENAI_API_KEY=your-api-key-here
OPENAI_MODEL=gpt-4o-mini
```

### API Key Setup

1. Register for an OpenAI account at https://platform.openai.com
2. Navigate to API keys at https://platform.openai.com/api-keys
3. Create a new secret key and copy it
4. Add your key to `assignment_3\.env` by replacing the placeholder value

**Important**: Keep `.env` private. The `.env` and `.venv` files are ignored by Git, so do not commit your API key.

### Model Selection

The script supports multiple OpenAI models with different pricing:

- `gpt-4o`: Most capable model (1.5¢ input / 6¢ output per 1K tokens)
- `gpt-4o-mini`: Cost-effective, faster (0.15¢ input / 0.6¢ output per 1K tokens)
- `gpt-4-turbo`: High performance (1¢ input / 3¢ output per 1K tokens)
- `gpt-3.5-turbo`: Legacy, lower cost (0.5¢ input / 1.5¢ output per 1K tokens)

Update the `OPENAI_MODEL` variable in `.env` to switch models.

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
- Estimates tokens using `tiktoken` library
- Counts prompt tokens and completion tokens separately
- Tracks cumulative token usage

### Cost Calculation
- Real-time cost computation based on model pricing
- Separate input and output token costs
- Total API call cost and running total

### Prompt Templates
- **Code Review**: Analyze Python code for best practices
- **Content Summarization**: Summarize articles or documents
- **Question Answering**: Answer questions based on context
- **Creative Writing**: Generate creative content with specific style

### Response Options
- **Standard**: Full response after completion
- **Streaming**: Real-time token streaming for immediate feedback

## Example Output

```
Chat Completion API - Token & Cost Analysis
============================================

Model: gpt-4o-mini
Temperature: 0.7

Prompt Template: Code Review
System: You are an expert Python code reviewer...

User Message: Review this code...

Response:
[AI response content]

Token Usage:
  Prompt tokens: 142
  Completion tokens: 287
  Total tokens: 429

Cost Analysis:
  Input cost: $0.0002 (142 tokens × 0.0015¢)
  Output cost: $0.0017 (287 tokens × 0.6¢)
  Total cost: $0.0019
  Running total: $0.0045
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
- API error handling and retry strategies
- Real-time monitoring of AI service usage
