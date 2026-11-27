# Assignment 3: Implementation Summary

## Overview
Assignment 3 is a Python script that demonstrates direct integration with OpenAI's Chat Completion API, featuring automated token counting and cost analysis. This assignment builds upon the core concepts of API integration from Assignment 1 while introducing more advanced topics.

## Key Learning Objectives

### 1. Direct API Integration
- Making REST API calls to OpenAI's Chat Completion endpoint
- Handling authentication with API keys
- Proper error handling for different HTTP status codes
- Request/response payload structure

### 2. Prompt Engineering
- System instructions vs user messages
- Reusable prompt templates for different use cases
- Dynamic prompt generation with variable substitution
- Context-aware messaging patterns

### 3. Token Economics
- Understanding token-based pricing models
- Accurate token counting using `tiktoken` library
- Separating prompt vs completion token costs
- Tracking cumulative usage across multiple calls

### 4. Cost Analysis
- Real-time cost calculation based on model pricing
- Per-call and cumulative cost tracking
- Different pricing tiers for different models
- Cost-benefit analysis for model selection

### 5. Advanced Features
- Multiple prompt templates for different use cases
- Enum-based template system for type safety
- Dataclass-based metrics tracking
- Comprehensive error handling and retry logic

## Project Structure

```
assignment_3/
├── assignment_3/
│   ├── assignment_3.py          # Main Python script
│   ├── README.md                # Comprehensive documentation
│   ├── requirements.txt          # Python dependencies
│   ├── .env.example             # Template for environment variables
│   └── .env                     # (Created locally) Your API key
├── Generative_AI_Use-Case_Brief_...  # Week 03 course materials
└── ...
```

## Implementation Details

### Core Classes

#### `TokenMetrics`
- Tracks prompt, completion, and total tokens
- Maintains cumulative token usage across calls
- Methods: `update()`, `to_dict()`

#### `CostMetrics`
- Calculates input and output costs separately
- Maintains cumulative cost tracking
- Integrates with model pricing dictionary
- Methods: `calculate()`, `to_dict()`

#### `CompletionResponse`
- Encapsulates API response with metrics
- Provides structured access to content, tokens, and costs
- Includes model and temperature metadata

#### `ChatCompletionClient`
- Main API client for OpenAI integration
- Manages API calls and authentication
- Handles tokenization for cost estimation
- Supports template-based message creation
- Key methods:
  - `count_tokens()`: Count tokens in text
  - `estimate_message_tokens()`: Estimate overhead
  - `call_chat_completion()`: Make API calls
  - `call_with_template()`: Template-based calls

### Model Pricing
Built-in pricing for common models (cost per 1K tokens):
- **gpt-4o**: $0.015 input / $0.060 output
- **gpt-4o-mini**: $0.0015 input / $0.006 output (most economical)
- **gpt-4-turbo**: $0.010 input / $0.030 output
- **gpt-3.5-turbo**: $0.0005 input / $0.0015 output (legacy)

### Prompt Templates

1. **Code Review**: Analyze Python code for best practices
2. **Summarization**: Create concise summaries of content
3. **Question Answering**: Answer questions with provided context
4. **Creative Writing**: Generate creative content with specific style

## Running the Assignment

### Setup (First Time)
```powershell
# Create virtual environment
py -3.14 -m venv .venv

# Install dependencies
.\.venv\Scripts\python.exe -m pip install -r .\assignment_3\requirements.txt

# Copy environment template and add your API key
if (-not (Test-Path .\assignment_3\.env)) { Copy-Item .\assignment_3\.env.example .\assignment_3\.env }

# Edit .env and replace your-api-key-here with your actual OpenAI API key
```

### Running (Any Time)
```powershell
# Option 1: Direct execution
.\.venv\Scripts\python.exe .\assignment_3\assignment_3.py

# Option 2: Activate and run
.\.venv\Scripts\Activate.ps1
python .\assignment_3\assignment_3.py
```

## Expected Output Example

```
============================================================
Chat Completion API - Token & Cost Analysis
============================================================

Model:       gpt-4o-mini
Temperature: 0.7

============================================================
Example 1: Code Review
============================================================

Response:
------------------------------------------------------------
Your code implements a simple average calculation. Here are
some observations:

1. **Correctness**: The logic is correct but doesn't handle
   empty lists (will raise ZeroDivisionError).
2. **Performance**: Consider using sum() built-in for clarity
3. **Readability**: Variable names are clear
...
------------------------------------------------------------

Token Usage:
  Prompt tokens:      142
  Completion tokens:   287
  Total tokens:        429
  Cumulative tokens:   429

Cost Analysis:
  Input cost:    $0.000213
  Output cost:   $0.001722
  Total cost:    $0.001935
  Running total: $0.001935
```

## Cost Estimation Reference

### Token to Word Conversion
- 1 token ≈ 4 characters or 0.75 words
- 100 words ≈ 75 tokens
- Average paragraph (200 words) ≈ 150 tokens

### Model Cost Comparison Example
For 1000 input tokens + 500 output tokens:

| Model | Input Cost | Output Cost | Total |
|-------|-----------|-----------|-------|
| gpt-4o-mini | $0.0015 | $0.003 | $0.0045 |
| gpt-3.5-turbo | $0.0005 | $0.0075 | $0.008 |
| gpt-4-turbo | $0.010 | $0.015 | $0.025 |
| gpt-4o | $0.015 | $0.03 | $0.045 |

## Error Handling

The script handles common errors:
- **Missing API key**: Clear message pointing to .env setup
- **Invalid API key**: Specific 401 error message
- **Model not found**: 404 error with link to available models
- **Rate limiting**: 429 error with retry guidance
- **Network errors**: Connection timeout handling
- **Unexpected responses**: JSON parsing error handling

## Comparison with Assignment 1

| Aspect | Assignment 1 | Assignment 3 |
|--------|------------|------------|
| API Type | RESTful Data API | Generative AI API |
| Response Type | JSON structured data | Natural language text |
| Authentication | API key in query params | Bearer token in header |
| Pricing Model | Fixed quotas | Token-based usage |
| Complexity | Simple data retrieval | Advanced with token tracking |
| Cost Analysis | Not applicable | Real-time calculation |

## Extension Ideas

Students can extend this assignment by:

1. **Interactive Mode**: Accept user prompts and template selection
2. **Cost Optimization**: Compare costs across different models
3. **Response Streaming**: Implement streaming responses for real-time output
4. **Caching**: Store responses to avoid duplicate API calls
5. **Batch Processing**: Process multiple prompts with aggregated reporting
6. **Custom Templates**: Allow users to define new prompt templates
7. **Performance Metrics**: Track response latency and throughput
8. **Budget Alerts**: Warn when costs exceed thresholds
9. **Response Quality Analysis**: Evaluate response quality by template
10. **API Rate Limiting**: Implement smart rate limiting and backoff

## Security Considerations

- **API Key Management**: Never commit .env to Git
- **Input Validation**: Sanitize user inputs before sending to API
- **Secret Rotation**: Regularly rotate API keys
- **Rate Limiting**: Implement client-side rate limiting
- **Cost Monitoring**: Track usage to prevent unexpected charges
- **Environment Isolation**: Use different keys for dev/prod

## References

- OpenAI API Documentation: https://platform.openai.com/docs
- Token Pricing: https://openai.com/pricing
- Tiktoken Library: https://github.com/openai/tiktoken
- Best Practices: https://platform.openai.com/docs/guides/production-best-practices

## Troubleshooting Guide

| Issue | Solution |
|-------|----------|
| ModuleNotFoundError | Install requirements: `pip install -r requirements.txt` |
| "Invalid API key" | Check key at https://platform.openai.com/api-keys |
| "Model not found" | Verify model name in .env matches available models |
| "Rate limit exceeded" | Wait before retrying, consider upgrading account |
| Connection timeout | Check internet connection, OpenAI API status |
| Token count mismatch | Regenerate with current tiktoken version |

## Assessment Criteria

This assignment demonstrates understanding of:
✓ Direct API integration and authentication
✓ Request/response handling and error management
✓ Token-based pricing models
✓ Prompt engineering principles
✓ Cost analysis and monitoring
✓ Python OOP with dataclasses and enums
✓ Secure credential management
✓ Real-world API usage patterns
