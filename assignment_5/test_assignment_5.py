import json
import unittest

from pydantic import ValidationError

from assignment_5 import (
    Answer,
    ContextWindowError,
    OutputParseError,
    PydanticOutputParser,
    QueryInput,
    QueryPipeline,
    build_messages,
    estimate_message_tokens,
    estimate_tokens,
)


class FakeChatModel:
    def __init__(self, response: str) -> None:
        self.response = response
        self.calls: list[tuple[list[dict[str, str]], int]] = []

    def complete(
        self,
        messages: list[dict[str, str]],
        *,
        max_output_tokens: int,
    ) -> str:
        self.calls.append((messages, max_output_tokens))
        return self.response


class QueryInputTests(unittest.TestCase):
    def test_strips_input_and_rejects_blank_values(self):
        query = QueryInput(question="  What changed? ", context="  A change. ")

        self.assertEqual(query.question, "What changed?")
        self.assertEqual(query.context, "A change.")
        with self.assertRaises(ValidationError):
            QueryInput(question="  ", context="A change.")

    def test_rejects_unexpected_fields(self):
        with self.assertRaises(ValidationError):
            QueryInput(question="What changed?", context="A change.", extra="no")

    def test_enforces_input_length_limits(self):
        QueryInput(question="q" * 2_000, context="c" * 12_000)

        with self.assertRaises(ValidationError):
            QueryInput(question="q" * 2_001, context="Context")
        with self.assertRaises(ValidationError):
            QueryInput(question="Question", context="c" * 12_001)


class OutputParserTests(unittest.TestCase):
    def setUp(self):
        self.parser = PydanticOutputParser(Answer)

    def test_parses_valid_output(self):
        parsed = self.parser.parse(
            '{"answer":"Done","key_points":["Updated"],"confidence":0.8}'
        )

        self.assertIsInstance(parsed, Answer)
        self.assertEqual(parsed.answer, "Done")

    def test_rejects_malformed_and_schema_invalid_json(self):
        with self.assertRaises(OutputParseError):
            self.parser.parse("{not json}")
        with self.assertRaises(OutputParseError):
            self.parser.parse(
                '{"answer":"Done","key_points":[],"confidence":1.2}'
            )

    def test_rejects_unknown_output_fields(self):
        with self.assertRaises(OutputParseError):
            self.parser.parse(
                '{"answer":"Done","key_points":["Updated"],'
                '"confidence":0.8,"unexpected":true}'
            )

    def test_rejects_boolean_confidence_and_nonstandard_json_constants(self):
        with self.assertRaises(OutputParseError):
            self.parser.parse(
                '{"answer":"Done","key_points":["Updated"],"confidence":true}'
            )
        with self.assertRaises(OutputParseError):
            self.parser.parse(
                '{"answer":"Done","key_points":["Updated"],"confidence":NaN}'
            )
        with self.assertRaises(OutputParseError):
            self.parser.parse(None)

    def test_rejects_blank_key_points_and_out_of_range_confidence(self):
        invalid_outputs = [
            {"answer": "  ", "key_points": ["Point"], "confidence": 0.5},
            {"answer": "Done", "key_points": ["  "], "confidence": 0.5},
            {"answer": "Done", "key_points": [], "confidence": 0.5},
            {"answer": "Done", "key_points": ["Point"] * 6, "confidence": 0.5},
            {"answer": "Done", "key_points": ["Point"], "confidence": -0.01},
            {"answer": "Done", "key_points": ["Point"], "confidence": 1.01},
        ]
        for output in invalid_outputs:
            with self.subTest(output=output):
                with self.assertRaises(OutputParseError):
                    self.parser.parse(json.dumps(output))

    def test_accepts_confidence_boundaries_and_five_key_points(self):
        for confidence in (0, 1):
            with self.subTest(confidence=confidence):
                answer = self.parser.parse(
                    json.dumps(
                        {
                            "answer": "Done",
                            "key_points": ["Point"] * 5,
                            "confidence": confidence,
                        }
                    )
                )
                self.assertEqual(answer.confidence, confidence)
                self.assertEqual(len(answer.key_points), 5)


class QueryPipelineTests(unittest.TestCase):
    def test_validates_builds_invokes_and_parses_in_order(self):
        response = json.dumps(
            {"answer": "It changed.", "key_points": ["One change"], "confidence": 0.9}
        )
        model = FakeChatModel(response)
        pipeline = QueryPipeline(
            model,
            context_window_tokens=4_096,
            output_reserve_tokens=256,
        )

        answer = pipeline.run(
            {"question": "What changed?", "context": "The release changed one thing."}
        )

        self.assertEqual(answer.answer, "It changed.")
        self.assertEqual(len(model.calls), 1)
        messages, output_limit = model.calls[0]
        self.assertEqual(output_limit, 256)
        self.assertIn("using only the supplied context", messages[0]["content"])
        self.assertIn("JSON object matching this schema", messages[0]["content"])
        self.assertIn("The release changed one thing.", messages[1]["content"])

    def test_invalid_input_fails_before_model_call(self):
        model = FakeChatModel("{}")

        with self.assertRaises(ValidationError):
            QueryPipeline(model).run({"question": " ", "context": "Context"})

        self.assertEqual(model.calls, [])

    def test_over_budget_prompt_fails_before_model_call(self):
        model = FakeChatModel("{}")
        pipeline = QueryPipeline(
            model,
            context_window_tokens=128,
            output_reserve_tokens=32,
        )

        with self.assertRaises(ContextWindowError):
            pipeline.run({"question": "Question?", "context": "x" * 1_000})

        self.assertEqual(model.calls, [])

    def test_prompt_at_budget_boundary_is_accepted(self):
        query = {"question": "Question?", "context": "Context."}
        prompt_tokens = estimate_message_tokens(
            build_messages(QueryInput.model_validate(query))
        )
        model = FakeChatModel(
            '{"answer":"Done","key_points":["Point"],"confidence":1}'
        )
        pipeline = QueryPipeline(
            model,
            context_window_tokens=prompt_tokens + 32,
            output_reserve_tokens=32,
        )

        result = pipeline.run(query)

        self.assertEqual(result.confidence, 1)
        self.assertEqual(len(model.calls), 1)

    def test_context_configuration_requires_positive_integers(self):
        for value in (True, 4.5):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    QueryPipeline(FakeChatModel("{}"), context_window_tokens=value)

    def test_token_budget_uses_utf8_byte_count(self):
        self.assertEqual(estimate_tokens("x" * 100), 100)
        self.assertEqual(estimate_tokens("é"), 2)

    def test_message_estimate_includes_framing(self):
        self.assertGreater(estimate_message_tokens([{"role": "user", "content": "x"}]), 0)


if __name__ == "__main__":
    unittest.main()
