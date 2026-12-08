"""Compare saved ticket predictions with gold labels and print offline scores."""

import argparse
import json
from pathlib import Path


EXAMPLES_DIR = Path(__file__).resolve().parent
READINESS = ("ready", "needs_clarification", "not_ready")
ACCEPTANCE_CRITERIA = ("missing", "partial", "sufficient")


def reject_non_json_constant(value):
    raise ValueError(f"{value} is not valid JSON")


def load_records(path):
    records = {}
    with path.open(encoding="utf-8") as source:
        for line_number, line in enumerate(source, start=1):
            location = f"{path}:{line_number}"
            try:
                record = json.loads(line, parse_constant=reject_non_json_constant)
            except ValueError as error:
                raise ValueError(f"{location}: malformed JSONL: {error}") from error
            if not isinstance(record, dict):
                raise ValueError(f"{location}: expected a JSON object")
            issue_key = record.get("issue_key")
            if not isinstance(issue_key, str) or not issue_key.strip():
                raise ValueError(f"{location}: expected a non-empty issue_key")
            if issue_key in records:
                raise ValueError(f"{location}: duplicate issue_key {issue_key!r}")
            records[issue_key] = record
    return records


def predicted_status(analysis, field):
    category = analysis.get(field)
    if isinstance(category, dict):
        return category.get("status")
    return None


def print_score(label, numerator, denominator):
    percentage = f"{numerator / denominator:.1%}" if denominator else "N/A"
    print(f"{label}: {numerator}/{denominator} ({percentage})")


def evaluate(gold_path, results_path):
    gold = load_records(gold_path)
    if not gold:
        raise ValueError(f"{gold_path}: gold file is empty")
    results = load_records(results_path)
    scored = readiness_correct = acceptance_correct = 0
    disagreements = []
    unscored = []

    for issue_key in sorted(gold):
        label = gold[issue_key]
        expected_readiness = label.get("expected_readiness")
        expected_acceptance = label.get("expected_acceptance_criteria")
        if expected_readiness not in READINESS:
            raise ValueError(
                f"{gold_path}: {issue_key}: invalid expected_readiness {expected_readiness!r}"
            )
        if expected_acceptance not in ACCEPTANCE_CRITERIA:
            raise ValueError(
                f"{gold_path}: {issue_key}: invalid expected_acceptance_criteria "
                f"{expected_acceptance!r}"
            )

        result = results.get(issue_key)
        if result is None:
            unscored.append(f"{issue_key}: missing result")
            continue
        status = result.get("status")
        if status != "succeeded":
            unscored.append(f"{issue_key}: expected succeeded status, got {status!r}")
            continue
        analysis = result.get("analysis")
        if not isinstance(analysis, dict):
            unscored.append(f"{issue_key}: missing or invalid analysis object")
            continue
        readiness = predicted_status(analysis, "readiness")
        acceptance = predicted_status(analysis, "acceptance_criteria")
        invalid_categories = []
        if readiness not in READINESS:
            invalid_categories.append(f"invalid readiness status {readiness!r}")
        if acceptance not in ACCEPTANCE_CRITERIA:
            invalid_categories.append(f"invalid acceptance-criteria status {acceptance!r}")
        if invalid_categories:
            unscored.append(f"{issue_key}: " + " | ".join(invalid_categories))
            continue

        scored += 1
        differences = []
        if readiness == expected_readiness:
            readiness_correct += 1
        else:
            differences.append(f"readiness gold={expected_readiness}, predicted={readiness}")
        if acceptance == expected_acceptance:
            acceptance_correct += 1
        else:
            differences.append(
                f"acceptance criteria gold={expected_acceptance}, predicted={acceptance}"
            )
        if differences:
            disagreements.append(f"{issue_key}: " + " | ".join(differences))

    print_score("Coverage", scored, len(gold))
    print_score("Readiness accuracy", readiness_correct, scored)
    print_score("Acceptance-criteria accuracy", acceptance_correct, scored)
    print("Disagreements:")
    print("\n".join(disagreements) if disagreements else "None")
    print("Unscored:")
    print("\n".join(unscored) if unscored else "None")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gold", type=Path, default=EXAMPLES_DIR / "eval_gold.jsonl")
    parser.add_argument(
        "--results", type=Path, default=EXAMPLES_DIR / "ticket_quality_results_sample.jsonl"
    )
    args = parser.parse_args()
    try:
        evaluate(args.gold, args.results)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Evaluation failed: {error}\n")


if __name__ == "__main__":
    main()
