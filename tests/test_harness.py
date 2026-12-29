import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from eval_harness import build_markdown_report, extract_python_block, score_response, TaskResult


class TestEvalHarness(unittest.TestCase):
    def test_extract_python_block(self):
        text = "Here is the fix:\n```python\ndef f(x):\n    return x + 1\n```"
        code = extract_python_block(text)
        self.assertIsNotNone(code)
        self.assertIn("def f(x):", code)

    def test_score_raw_json_pass(self):
        raw = '{"language": "python", "is_compiled_only": false, "strengths": ["readable", "fast to prototype", "rich ecosystem"]}'
        checks = {
            "require_raw_json": True,
            "required_json_keys": ["language", "is_compiled_only", "strengths"],
            "forbid_substrings": ["```"],
        }
        score, passed, _ = score_response(raw, checks)
        self.assertTrue(passed)
        self.assertEqual(score, 1.0)

    def test_score_raw_json_fail_with_fences(self):
        raw = '```json\n{"language": "python"}\n```'
        checks = {
            "require_raw_json": True,
            "required_json_keys": ["language", "is_compiled_only"],
            "forbid_substrings": ["```"],
        }
        score, passed, details = score_response(raw, checks)
        self.assertFalse(passed)
        self.assertFalse(details["forbids:```"])
        self.assertFalse(details["valid_raw_json"])
        self.assertLess(score, 1.0)

    def test_score_python_ast_validation(self):
        good = "```python\ndef add(a, b):\n    return a + b\n```"
        score, passed, details = score_response(good, {"extract_python_ast": True})
        self.assertTrue(passed)
        self.assertEqual(score, 1.0)
        self.assertTrue(details["valid_python_syntax"])

    def test_markdown_report_contains_leaderboard(self):
        sample = [
            TaskResult(
                model="nvidia/test-model",
                task_id="t1",
                category="code_review",
                title="Test task",
                passed=True,
                score=1.0,
                latency_ms=420,
                prompt_tokens=20,
                completion_tokens=40,
                check_details={"ok": True},
                response_preview="ok",
            )
        ]
        md = build_markdown_report(sample, "2026-12-29T00:00:00+00:00")
        self.assertIn("## Model Leaderboard", md)
        self.assertIn("nvidia/test-model", md)
        self.assertIn("1/1 (100%)", md)


if __name__ == "__main__":
    unittest.main()
