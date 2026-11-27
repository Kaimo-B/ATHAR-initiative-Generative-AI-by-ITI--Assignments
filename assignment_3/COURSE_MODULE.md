# Week 03: Gen-AI Tools for the Modern Developer - Assignment 3

## Module Overview

**Assignment 3** builds on the API integration concepts from Assignment 1 and introduces students to working with **Generative AI APIs**, specifically OpenAI's Chat Completion API. This module covers the practical aspects of integrating AI capabilities into applications, including cost management through token economics.

## Week 03 Topics

### 1. Direct API Integration
**What:** Making HTTP requests directly to AI service APIs
**Why:** Provides low-level control and understanding of how AI services work
**How:** 
- REST API fundamentals (GET, POST, headers, authentication)
- Bearer token authentication
- Request/response payload structure
- Status code handling and error responses

**Example:**
```python
response = requests.post(
    "https://api.openai.com/v1/chat/completions",
    headers={"Authorization": f"Bearer {api_key}"},
    json={
        "model": "gpt-4o-mini",
        "messages": [{"role": "user", "content": "Hello!"}],
        "temperature": 0.7,
    }
)
```

### 2. Prompt Templates & System Instructions
**What:** Structured approaches to composing AI prompts
**Why:** Consistency, reusability, and reliable AI behavior
**How:**
- System messages define AI role and behavior
- Templates allow parameterized prompts
- Different templates for different use cases

**Example System Messages:**
```python
# Code Reviewer
"You are an expert Python code reviewer..."

# Summarizer
"You are a skilled content summarizer..."

# Q&A Assistant
"You are a helpful assistant that answers questions..."
```

### 3. Token Economics
**What:** Understanding how AI services price their APIs
**Why:** Cost management and optimization
**Key Concepts:**
- **Tokens**: Basic unit of text (roughly 4 chars or 1 word)
- **Token Counting**: Knowing exactly how many tokens you're sending/receiving
- **Pricing Tiers**: Different models cost different amounts
- **Optimization**: Choosing models based on cost/performance tradeoff

**Token Reference:**
```
1 token     ≈ 4 characters or 0.75 words
100 tokens  ≈ 75 words
1K tokens   ≈ 750 words
```

**Pricing Comparison (input tokens per $1):**
```
gpt-3.5-turbo: 2,000 tokens per $1 (cheapest)
gpt-4o-mini:   667 tokens per $1
gpt-4-turbo:   100 tokens per $1
gpt-4o:        67 tokens per $1 (most capable)
```

### 4. Streaming Responses
**What:** Receiving AI responses in real-time chunks
**Why:** Better UX for long responses, real-time feedback
**How:** 
- API sends `server-sent events` (SSE) format
- Each chunk updates the response incrementally
- Useful for chat interfaces and long-form content

**Benefits:**
- Faster perceived response time
- Can start processing before completion
- Better for interactive applications

### 5. Cost Calculation & Monitoring
**What:** Automatically calculating and tracking API costs
**Why:** 
- Budget management
- Performance optimization
- Charge-back and cost allocation
- Price forecasting

**Formula:**
```
Cost = (prompt_tokens × input_price/1000) + (completion_tokens × output_price/1000)
```

**Example Calculation:**
```python
# Using gpt-4o-mini ($0.0015 per 1K input, $0.006 per 1K output)
prompt_tokens = 100        # Your question
completion_tokens = 250    # AI's answer
input_cost = (100 × 0.0015) / 1000 = $0.00015
output_cost = (250 × 0.006) / 1000 = $0.0015
total_cost = $0.00165
```

## Assignment 3 Implementation

### Learning Outcomes
Students will:
✓ Make authenticated API requests to production AI services
✓ Parse and handle JSON responses
✓ Count tokens using the tiktoken library
✓ Calculate real-time costs for API usage
✓ Implement prompt templates for different tasks
✓ Handle API errors gracefully
✓ Track metrics across multiple API calls
✓ Design cost-aware AI applications

### Code Architecture

```
ChatCompletionClient
├── __init__(api_key, model, temperature)
├── count_tokens(text)
├── estimate_message_tokens(messages)
├── call_chat_completion(messages)
└── call_with_template(template, **kwargs)

PromptTemplate (Enum)
├── CODE_REVIEW
├── SUMMARIZATION
├── QA
└── CREATIVE_WRITING

TokenMetrics
├── prompt_tokens
├── completion_tokens
├── total_tokens
└── cumulative_tokens

CostMetrics
├── input_cost
├── output_cost
├── total_cost
└── cumulative_cost
```

### Key Classes & Methods

**ChatCompletionClient**
- Primary interface for API calls
- Manages authentication and request formatting
- Tracks tokens and costs automatically
- Supports template-based message creation

**TokenMetrics**
- Dataclass tracking token usage
- Maintains cumulative usage for cost analysis
- Provides dict export for logging

**CostMetrics**
- Calculates costs based on token usage and pricing
- Accumulates costs across multiple calls
- Supports different model pricing

**CompletionResponse**
- Encapsulates API response with associated metrics
- Includes model info, tokens, and costs
- Provides structured access to results

## Real-World Applications

### 1. Code Analysis Tools
```python
# Review code quality
response = client.call_with_template(
    PromptTemplate.CODE_REVIEW,
    code=source_code
)
# Cost: ~$0.002 per review
```

### 2. Document Processing
```python
# Summarize documents
response = client.call_with_template(
    PromptTemplate.SUMMARIZATION,
    content=article_text
)
# Cost: ~$0.001 per summary
```

### 3. Q&A Systems
```python
# Answer questions about documents
response = client.call_with_template(
    PromptTemplate.QA,
    context=document_context,
    question=user_question
)
# Cost: ~$0.0015 per Q&A pair
```

### 4. Content Generation
```python
# Generate content
response = client.call_with_template(
    PromptTemplate.CREATIVE_WRITING,
    style="science fiction",
    topic="time travel"
)
# Cost: ~$0.003 per piece
```

## Cost Optimization Strategies

### 1. Model Selection
- Use gpt-4o-mini for general tasks (~2% of gpt-4o cost)
- Use gpt-3.5-turbo for simple tasks (~1% of gpt-4o cost)
- Reserve gpt-4o for complex reasoning

### 2. Prompt Engineering
- Be concise in prompts (fewer input tokens)
- Ask for concise responses when possible
- Use few-shot examples efficiently

### 3. Caching
- Cache common question responses
- Reuse summarized content
- Avoid duplicate API calls

### 4. Batch Processing
- Process multiple requests in batches
- Reduce latency overhead
- Better cost per request

### 5. Temperature Adjustment
- Lower temperature (0-1) for deterministic tasks
- Higher temperature (1-2) for creative tasks
- Match temperature to use case needs

## Comparison with Other APIs

| Feature | NASA API (Assign. 1) | OpenAI API (Assign. 3) |
|---------|-------------------|----------------------|
| Response Type | Structured JSON | Natural Language |
| Rate Limiting | Fixed quota | Token-based |
| Cost Model | Free (with limits) | Pay-per-token |
| Response Time | Instant | Variable |
| Use Cases | Data retrieval | AI reasoning |
| Auth | Query param | Bearer token |

## Error Handling Scenarios

```python
# 401: Authentication Error
"Error: Invalid API key provided."

# 404: Model Not Found
"Error: Model 'gpt-999' not found."

# 429: Rate Limited
"Error: Rate limit exceeded. Wait before retrying."

# 500: Server Error
"Error: OpenAI API returned HTTP 500."

# Network Error
"Error: could not connect to OpenAI's API."
```

## Security Best Practices

1. **Never commit API keys** - Use `.env` and `.gitignore`
2. **Rotate keys regularly** - Change keys periodically
3. **Use environment variables** - Load from configuration
4. **Input validation** - Sanitize user inputs
5. **Rate limiting** - Implement client-side throttling
6. **Cost monitoring** - Alert on unusual usage
7. **Separate dev/prod keys** - Use different keys per environment

## Extension Challenges

### Beginner Level
- [ ] Add a custom prompt template
- [ ] Switch between different models
- [ ] Adjust temperature and observe differences
- [ ] Log all responses to a file

### Intermediate Level
- [ ] Implement response caching to reduce costs
- [ ] Add cost budgeting/alerts
- [ ] Implement streaming responses
- [ ] Support batch processing

### Advanced Level
- [ ] Multi-turn conversations with context
- [ ] Dynamic cost calculation across models
- [ ] Implement response quality metrics
- [ ] Build a simple AI chatbot interface
- [ ] Add statistical analysis of token/cost ratios

## Assessment Rubric

| Criterion | Excellent | Good | Acceptable | Needs Work |
|-----------|-----------|------|-----------|-----------|
| **API Integration** | Proper authentication, error handling | Correct API calls, basic errors | Calls work but limited error handling | Missing or broken API calls |
| **Token Counting** | Accurate tracking, correct calculations | Generally accurate, minor issues | Approximate counts | Incorrect or missing |
| **Cost Calculation** | Precise, multiple models supported | Correct for chosen model | Basic calculation present | Incorrect or missing |
| **Code Quality** | Clean, well-organized, documented | Good structure, readable | Functional but messy | Poorly organized |
| **Error Handling** | Comprehensive, user-friendly | Handles common errors | Basic error messages | Minimal error handling |

## Related Topics in Course

- **Week 01**: API fundamentals (HTTP, REST, JSON)
- **Week 02**: Authentication and secrets management
- **Week 03**: Generative AI APIs (this assignment)
- **Week 04**: Building AI applications
- **Week 05**: Production deployment and scaling

## Resources for Further Learning

### OpenAI Documentation
- API Reference: https://platform.openai.com/docs/api-reference
- Models: https://platform.openai.com/docs/models
- Best Practices: https://platform.openai.com/docs/guides/production-best-practices

### Token Economics
- Tokenizer Tool: https://platform.openai.com/tokenizer
- Pricing Page: https://openai.com/pricing/

### Python Libraries
- Requests: https://docs.python-requests.org/
- Tiktoken: https://github.com/openai/tiktoken
- Python-dotenv: https://python-dotenv.readthedocs.io/

## Summary

Assignment 3 provides hands-on experience with **production-grade AI API integration**. Students learn to:
- Authenticate with real AI services
- Manage costs through token economics
- Implement practical prompt engineering
- Handle real-world API complexity
- Build cost-aware applications

This prepares students for professional development with generative AI tools.
