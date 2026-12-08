"""Check that batch.py's JSONL output is accepted by report.py's input loader."""

import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from types import SimpleNamespace

from examples.batch import retrieve_batch
from examples.report import calculate_metrics, load_results
from tests.test_batch import FakeBatchClient


VALID_ANALYSIS = {
    "clarity": {"score": 4, "assessment": "Clear goal and scope."},
    "acceptance_criteria": {"status": "sufficient", "assessment": "Testable."},
    "ambiguities": [],
    "readiness": {
        "status": "ready",
        "rationale": "Enough detail to start implementation.",
        "questions": [],
    },
}


def succeeded(text, stop_reason="end_turn"):
    return SimpleNamespace(
        type="succeeded",
        message=SimpleNamespace(
            content=[SimpleNamespace(type="text", text=text)],
            stop_reason=stop_reason,
        ),
    )


class BatchReportContractTests(unittest.TestCase):
    def test_report_reads_every_result_type_written_by_batch(self):
        items = [
            SimpleNamespace(custom_id="DEMO-1", result=succeeded(json.dumps(VALID_ANALYSIS))),
            SimpleNamespace(
                custom_id="DEMO-2",
                result=succeeded('{"readiness":', stop_reason="max_tokens"),
            ),
            SimpleNamespace(
                custom_id="DEMO-3",
                result=SimpleNamespace(
                    type="errored",
                    error=SimpleNamespace(model_dump=lambda: {"type": "api_error"}),
                ),
            ),
            SimpleNamespace(custom_id="DEMO-4", result=SimpleNamespace(type="canceled")),
            SimpleNamespace(custom_id="DEMO-5", result=SimpleNamespace(type="expired")),
        ]
        client = FakeBatchClient(processing_status="ended", items=items)

        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "outputs" / "results.jsonl"
            with redirect_stdout(StringIO()):
                retrieve_batch(client, "msgbatch_test", output_path)

            lines = output_path.read_text(encoding="utf-8").splitlines()
            with redirect_stderr(StringIO()):
                analyses, statuses = load_results(output_path)

        self.assertEqual(len(lines), 5)
        self.assertTrue(all(isinstance(json.loads(line), dict) for line in lines))
        self.assertEqual([item["issue_key"] for item in analyses], ["DEMO-1"])
        self.assertEqual(
            dict(statuses),
            {
                "succeeded": 1,
                "invalid_analysis_json": 1,
                "errored": 1,
                "canceled": 1,
                "expired": 1,
            },
        )
        metrics = calculate_metrics(analyses, statuses)
        self.assertEqual(metrics["total_tickets"], 5)
        self.assertEqual(metrics["valid_analyses"], 1)
        self.assertEqual(metrics["other_results"], 4)
        self.assertEqual(metrics["ready_percentage"], 100.0)


if __name__ == "__main__":
    unittest.main()
