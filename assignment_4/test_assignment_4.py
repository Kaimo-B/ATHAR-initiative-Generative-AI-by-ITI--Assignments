import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from assignment_4 import (
    find_review_flags,
    main,
    parse_meeting,
    render_minutes,
)


class MeetingNotesTests(unittest.TestCase):
    def setUp(self):
        self.meeting_data = {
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
                            "deadline": "2027-02-20",
                        }
                    ],
                }
            ],
        }

    def test_parser_rejects_non_iso_meeting_date(self):
        self.meeting_data["meeting_date"] = "20270202"
        with self.assertRaisesRegex(ValueError, "YYYY-MM-DD"):
            parse_meeting(self.meeting_data)

    def test_parser_rejects_impossible_action_deadline(self):
        self.meeting_data["agenda"][0]["actions"][0]["deadline"] = "2027-02-30"
        with self.assertRaisesRegex(ValueError, "deadline.*YYYY-MM-DD"):
            parse_meeting(self.meeting_data)

    def test_parser_rejects_invalid_agenda_and_actions(self):
        self.meeting_data["agenda"] = []
        with self.assertRaisesRegex(ValueError, "agenda must be a non-empty list"):
            parse_meeting(self.meeting_data)
        self.meeting_data["agenda"] = [{"topic": "Test", "actions": {}}]
        with self.assertRaisesRegex(ValueError, "actions must be a list"):
            parse_meeting(self.meeting_data)

    def test_renderer_preserves_source_text_and_includes_review_checklist(self):
        minutes = render_minutes(parse_meeting(self.meeting_data), "en")

        self.assertIn("Review the equipment list.", minutes)
        self.assertIn("Lab coordinator", minutes)
        self.assertIn("Review checklist before approval", minutes)

    def test_missing_decision_and_action_owner_are_flagged(self):
        self.meeting_data["agenda"][0]["decision"] = ""
        self.meeting_data["agenda"][0]["actions"][0]["owner_role"] = ""

        flags = find_review_flags(parse_meeting(self.meeting_data))

        self.assertEqual(len(flags), 2)
        self.assertIn("no decision was recorded", flags[0])
        self.assertIn("no responsible role-holder", flags[1])

    def test_renderer_shows_missing_information_in_arabic_output(self):
        self.meeting_data["agenda"][0]["decision"] = ""

        minutes = render_minutes(parse_meeting(self.meeting_data))

        self.assertIn("[لم يُسجل قرار]", minutes)
        self.assertIn("## نقاط تتطلب التحقق", minutes)

    def test_no_actions_is_rendered_without_an_owner_flag(self):
        self.meeting_data["agenda"][0]["actions"] = []
        meeting = parse_meeting(self.meeting_data)

        self.assertIn("No actions recorded.", render_minutes(meeting, "en"))
        self.assertEqual(find_review_flags(meeting), [])

    def test_cli_writes_markdown_from_json_input(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            input_path = Path(temporary_directory) / "notes.json"
            output_path = Path(temporary_directory) / "minutes.md"
            input_path.write_text(
                json.dumps(self.meeting_data), encoding="utf-8"
            )

            result = main(
                [
                    "--input",
                    str(input_path),
                    "--output",
                    str(output_path),
                    "--language",
                    "en",
                ]
            )

            self.assertEqual(result, 0)
            self.assertIn("Program council", output_path.read_text(encoding="utf-8"))

    def test_cli_refuses_to_overwrite_input_file(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            input_path = Path(temporary_directory) / "notes.json"
            input_path.write_text(
                json.dumps(self.meeting_data), encoding="utf-8"
            )

            result = main(["--input", str(input_path), "--output", str(input_path)])

            self.assertEqual(result, 1)
            self.assertTrue(input_path.exists())

    def test_cli_process_renders_sample_in_both_languages(self):
        script = Path(__file__).with_name("assignment_4.py")
        sample = Path(__file__).with_name("sample_minutes.json")
        environment = os.environ.copy()
        environment["PYTHONUTF8"] = "1"
        with tempfile.TemporaryDirectory() as temporary_directory:
            for language, heading in (("ar", "مسودة محضر اجتماع"), ("en", "Meeting minutes draft")):
                output_path = Path(temporary_directory) / f"{language}.md"
                result = subprocess.run(
                    [sys.executable, str(script), "--input", str(sample),
                     "--output", str(output_path), "--language", language],
                    capture_output=True, text=True, encoding="utf-8", env=environment,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("Review flags: 2", result.stdout)
                self.assertIn("no decision was recorded", result.stderr)
                self.assertIn(heading, output_path.read_text(encoding="utf-8"))
                self.assertIn("منسق المعامل", output_path.read_text(encoding="utf-8"))

    def test_cli_process_reports_invalid_json_without_writing_output(self):
        script = Path(__file__).with_name("assignment_4.py")
        with tempfile.TemporaryDirectory() as temporary_directory:
            input_path = Path(temporary_directory) / "notes.json"
            input_path.write_text("{", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(script), "--input", str(input_path)],
                capture_output=True, text=True, encoding="utf-8",
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("Could not read valid UTF-8 JSON", result.stderr)
            self.assertFalse(input_path.with_suffix(".md").exists())

    def test_cli_process_writes_default_output_next_to_input(self):
        script = Path(__file__).with_name("assignment_4.py")
        with tempfile.TemporaryDirectory() as temporary_directory:
            input_path = Path(temporary_directory) / "notes.json"
            input_path.write_text(json.dumps(self.meeting_data), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(script), "--input", str(input_path)],
                capture_output=True, text=True, encoding="utf-8",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Review flags: 0", result.stdout)
            self.assertTrue(input_path.with_suffix(".md").is_file())


if __name__ == "__main__":
    unittest.main()
