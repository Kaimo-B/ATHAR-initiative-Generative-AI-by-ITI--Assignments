# Pydantic-validated LLM query pipeline

## Goal

Implement a provider-neutral query pipeline. It accepts a question and source
context, builds a prompt containing the output schema, calls a chat-model
adapter, and validates the returned JSON as a Pydantic model.

## Pipeline contract

1. Validate input as `QueryInput`.
   - `question`: non-empty after trimming, at most 2,000 characters.
   - `context`: non-empty after trimming, at most 12,000 characters.
   - Reject extra fields.
2. Build system and user messages. The system message must direct the model to
   answer only from the provided context and return JSON matching the
   `Answer` schema.
3. Estimate prompt size, including message framing. If the estimate plus the
   reserved output tokens exceeds the configured context window, raise
   `ContextWindowError`. Do not silently drop or truncate input.
4. Call an injected model adapter with the messages and reserved output limit.
5. Parse the adapter's JSON response and validate it as `Answer`.
   - `answer`: non-empty string.
   - `key_points`: between 1 and 5 non-empty strings.
   - `confidence`: number from 0 to 1 inclusive.
   - Reject extra fields.
   - Invalid JSON or invalid fields must raise `OutputParseError`.

The reference context estimator budgets UTF-8 bytes as a conservative proxy
for text tokens and adds a fixed message-framing allowance. It is provider
neutral, not an exact tokenizer or guarantee of a model's actual token count.
A production adapter should use its provider's tokenizer and actual model
limits.

## Required design

- Use Python 3.11+ and Pydantic 2.
- Keep input validation, prompt building, model invocation, and output parsing
  as distinct pipeline stages.
- Use a small model protocol/interface so real providers can be substituted.
- The offline `DemoChatModel` exists only to make the sample executable and
  tests deterministic; it does not generate an answer.
- Never include API keys in source code or committed configuration.

## Manual checks

- A valid question and context produce an `Answer` instance.
- Blank input is rejected before the model adapter is called.
- An over-budget prompt fails before the model adapter is called.
- Malformed JSON and schema-invalid JSON are rejected by the parser.
- A valid response containing unknown fields is rejected.
