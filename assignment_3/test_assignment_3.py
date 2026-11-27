import unittest
from unittest.mock import Mock, patch

from assignment_3 import (
    MODEL_PRICING,
    ChatCompletionClient,
    CostMetrics,
    PromptTemplate,
    build_template_messages,
    get_user_request,
)


class CostMetricsTests(unittest.TestCase):
    def test_gpt_6_luna_cost_uses_input_output_and_cached_rates(self):
        metrics = CostMetrics()

        metrics.calculate(
            prompt_tokens=1000,
            completion_tokens=1000,
            pricing=MODEL_PRICING["gpt-6-luna"],
            cached_prompt_tokens=100,
        )

        self.assertAlmostEqual(metrics.input_cost, 0.000091)
        self.assertAlmostEqual(metrics.cached_input_cost, 0.000001)
        self.assertAlmostEqual(metrics.output_cost, 0.0005)
        self.assertAlmostEqual(metrics.total_cost, 0.000591)

    def test_gpt_6_luna_long_context_multiplier_is_applied(self):
        metrics = CostMetrics()

        metrics.calculate(
            prompt_tokens=272_001,
            completion_tokens=1,
            pricing=MODEL_PRICING["gpt-6-luna"],
        )

        self.assertAlmostEqual(metrics.input_cost, 0.0544002)
        self.assertAlmostEqual(metrics.output_cost, 0.00000075)


class ChatCompletionClientTests(unittest.TestCase):
    def test_completion_sends_output_limit_and_uses_api_usage(self):
        client = ChatCompletionClient("test-key", max_output_tokens=64)
        api_response = Mock(
            status_code=200,
            ok=True,
        )
        api_response.json.return_value = {
            "choices": [{"message": {"content": "Hello"}}],
            "usage": {
                "prompt_tokens": 12,
                "completion_tokens": 5,
                "prompt_tokens_details": {"cached_tokens": 2},
            },
        }

        with patch("assignment_3.requests.post", return_value=api_response) as post:
            response = client.call_chat_completion(
                [{"role": "user", "content": "Hi"}]
            )

        payload = post.call_args.kwargs["json"]
        self.assertEqual(payload["max_completion_tokens"], 64)
        self.assertEqual(response.content, "Hello")
        self.assertEqual(response.tokens.prompt_tokens, 12)
        self.assertEqual(response.tokens.cached_prompt_tokens, 2)
        self.assertEqual(response.tokens.completion_tokens, 5)

    def test_api_key_validation_reports_unauthorized_key(self):
        client = ChatCompletionClient("invalid-key")
        api_response = Mock(status_code=401)

        with patch("assignment_3.requests.get", return_value=api_response):
            with self.assertRaisesRegex(ValueError, "Invalid OpenAI API key"):
                client.validate_api_key()

    def test_output_limit_cannot_exceed_model_maximum(self):
        with self.assertRaisesRegex(ValueError, "cannot exceed 128,000"):
            ChatCompletionClient("test-key", max_output_tokens=128_001)

    def test_template_messages_include_user_content(self):
        messages = build_template_messages(
            PromptTemplate.SUMMARIZATION,
            content="Some text",
        )

        self.assertIn("Some text", messages[1]["content"])

    def test_user_can_enter_a_multiline_custom_prompt(self):
        user_input = ["1", "First line", "Second line", "END"]
        with patch("builtins.input", side_effect=user_input):
            use_case, messages = get_user_request()

        self.assertEqual(use_case, "Custom prompt")
        self.assertEqual(
            messages,
            [{"role": "user", "content": "First line\nSecond line"}],
        )


if __name__ == "__main__":
    unittest.main()
