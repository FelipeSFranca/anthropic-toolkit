import json
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from examples.eval import evaluate


def gold_label(key, readiness="ready", acceptance="sufficient"):
    return {
        "issue_key": key,
        "expected_readiness": readiness,
        "expected_acceptance_criteria": acceptance,
    }


def prediction(key, readiness="ready", acceptance: object = "sufficient", status="succeeded"):
    return {
        "issue_key": key,
        "status": status,
        "analysis": {
            "readiness": {"status": readiness},
            "acceptance_criteria": {"status": acceptance},
        },
    }


class EvaluationTests(unittest.TestCase):
    def setUp(self):
        temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)
        self.gold_path = Path(temp_dir.name) / "gold.jsonl"
        self.results_path = Path(temp_dir.name) / "results.jsonl"

    def run_evaluation(self, gold, results):
        self.gold_path.write_text(gold, encoding="utf-8")
        self.results_path.write_text(results, encoding="utf-8")
        with redirect_stdout(StringIO()) as output:
            evaluate(self.gold_path, self.results_path)
        return output.getvalue().splitlines()

    def test_joins_unordered_results_and_scores_categories_independently(self):
        gold = [gold_label("A"), gold_label("B", "not_ready", "missing")]
        results = [prediction("B", "not_ready", "partial"), prediction("A")]
        lines = self.run_evaluation(
            "\n".join(map(json.dumps, gold)), "\n".join(map(json.dumps, results))
        )
        self.assertEqual(lines, [
            "Coverage: 2/2 (100.0%)",
            "Readiness accuracy: 2/2 (100.0%)",
            "Acceptance-criteria accuracy: 1/2 (50.0%)",
            "Disagreements:",
            "B: acceptance criteria gold=missing, predicted=partial",
            "Unscored:",
            "None",
        ])

    def test_lists_disagreements_in_issue_key_order(self):
        gold = [gold_label(key) for key in ("C", "A", "B")]
        results = [
            prediction("B"),
            prediction("C", readiness="not_ready"),
            prediction("A", readiness="needs_clarification", acceptance="partial"),
        ]
        lines = self.run_evaluation(
            "\n".join(map(json.dumps, gold)), "\n".join(map(json.dumps, results))
        )
        self.assertEqual(lines[3:], [
            "Disagreements:",
            "A: readiness gold=ready, predicted=needs_clarification | "
            "acceptance criteria gold=sufficient, predicted=partial",
            "C: readiness gold=ready, predicted=not_ready",
            "Unscored:",
            "None",
        ])

    def test_missing_unsuccessful_and_invalid_predictions_are_unscored(self):
        gold = [gold_label(key) for key in ("D", "E", "C", "A", "B")]
        results = [
            prediction("A"),
            prediction("B", readiness="not_ready", status="errored"),
            prediction("C", readiness="not_ready", acceptance=["sufficient"]),
            {"issue_key": "E", "status": "succeeded", "analysis": []},
            prediction("OTHER", readiness="not_ready"),
        ]
        lines = self.run_evaluation(
            "\n".join(map(json.dumps, gold)), "\n".join(map(json.dumps, results))
        )
        self.assertEqual(lines, [
            "Coverage: 1/5 (20.0%)",
            "Readiness accuracy: 1/1 (100.0%)",
            "Acceptance-criteria accuracy: 1/1 (100.0%)",
            "Disagreements:",
            "None",
            "Unscored:",
            "B: expected succeeded status, got 'errored'",
            "C: invalid acceptance-criteria status ['sufficient']",
            "D: missing result",
            "E: missing or invalid analysis object",
        ])

    def test_rejects_empty_gold(self):
        with self.assertRaisesRegex(ValueError, r"gold\.jsonl: gold file is empty"):
            self.run_evaluation("", "")

    def test_empty_results_have_zero_coverage(self):
        self.assertEqual(self.run_evaluation(json.dumps(gold_label("A")), ""), [
            "Coverage: 0/1 (0.0%)",
            "Readiness accuracy: 0/0 (N/A)",
            "Acceptance-criteria accuracy: 0/0 (N/A)",
            "Disagreements:",
            "None",
            "Unscored:",
            "A: missing result",
        ])

    def test_rejects_bad_inputs(self):
        gold = json.dumps(gold_label("A"))
        result = json.dumps(prediction("A"))
        cases = [
            ("{", result, r"gold\.jsonl:1: malformed JSONL"),
            (gold, "{", r"results\.jsonl:1: malformed JSONL"),
            (gold + "\n" + gold, result, r"gold\.jsonl:2: duplicate issue_key"),
            (gold, result + "\n" + result, r"results\.jsonl:2: duplicate issue_key"),
            (json.dumps(gold_label("A", "unknown")), "", r"A: invalid expected_readiness"),
            (
                json.dumps(gold_label("A", acceptance="unknown")),
                "",
                r"A: invalid expected_acceptance_criteria",
            ),
        ]
        for labels, predictions, message in cases:
            with self.subTest(message=message):
                with self.assertRaisesRegex(ValueError, message):
                    self.run_evaluation(labels, predictions)


if __name__ == "__main__":
    unittest.main()
