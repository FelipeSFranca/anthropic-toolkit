# Anthropic Toolkit

Small Claude examples for software delivery. The featured workflow analyzes
Jira tickets for development readiness and turns saved predictions into a
report a product manager can review.

## Jira ticket quality

Open the [GitHub Pages demo](https://felipesfranca.github.io/anthropic-toolkit/ticket-readiness/)
or view the [repository copy of the report](site/ticket-readiness/index.html)
in a browser. The report summarizes model ratings and recommendations from
50 synthetic tickets. It illustrates the workflow and does not establish
real-world model performance.

### Inspect the sample and run the evaluation offline

Review the [synthetic Jira CSV](examples/jira_tickets_sample.csv) alongside the
[saved predictions](examples/ticket_quality_results_sample.jsonl). The separate
evaluation compares predictions for 13 of those tickets against
[draft human-review labels](examples/eval_gold.jsonl). The
[labeling guide](examples/eval_labeling.md) defines the categories, and the
[findings](examples/eval_findings.md) review the five disagreements and suggest
PM follow-up questions.

The report opens locally, and the evaluator runs with Python's standard library.
Both can be reviewed without an API key.

```bash
python examples/eval.py
```

The evaluator joins by `issue_key`. Coverage counts successful results with
valid predictions for both categories out of all labeled tickets. Both accuracy
scores use only scored tickets as their denominator. The output lists
disagreements and reasons for unscored tickets in issue-key order. These scores
measure agreement on a small synthetic set with draft labels.

### Run a new batch and report

New batch and report runs call the Claude API. In Git Bash, set up the project
environment from the repository root.

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
```

Set credentials and a model that supports structured JSON outputs in the
ignored `.env` file.

```dotenv
ANTHROPIC_API_KEY=your-api-key
ANTHROPIC_MODEL=your-model-id
```

The batch CSV requires `issue_key` and `summary`. Include `description` and
`acceptance_criteria` when available. Run these commands from the repository
root, retrieving after the batch ends.

```bash
python examples/batch.py submit examples/jira_tickets_sample.csv
python examples/batch.py retrieve
python examples/report.py
```

Submission stores the batch ID in `outputs/.batch_id`. Retrieval prints the
current counts if the batch is still processing. Once it ends, retrieval writes
`outputs/ticket_quality_results.jsonl`. The report reads that file, summarizes
valid analyses, and asks Claude for up to three insights using aggregate
metrics and up to six examples. It saves a self-contained HTML report to
`outputs/ticket_quality_report.html`.

Put real input CSVs in ignored `private_data/` and never commit them. Keep
artifacts from real runs in ignored `outputs/`. New CSVs are ignored by
default, with an explicit exception for the synthetic sample.

Use the existing CLI overrides to select another batch or keep runs in
separate directories.

```bash
python examples/batch.py submit private_data/tickets.csv --batch-id-file outputs/run-2/.batch_id
python examples/batch.py retrieve --batch-id msgbatch_... --output outputs/run-2/results.jsonl
python examples/report.py --input outputs/run-2/results.jsonl --output outputs/run-2/report.html --model your-model-id
```

## Repository modules

- [`examples/batch.py`](examples/batch.py) submits and retrieves Messages Batches.
- [`examples/report.py`](examples/report.py) generates HTML using the
  [report template](examples/templates/report.html).
- [`examples/eval.py`](examples/eval.py) scores saved results offline.
- [`site/`](site/) holds the public landing page and curated report.
- [`tests/`](tests/) contains the offline unit and integration tests.

### Other examples

[`examples/hello.py`](examples/hello.py) sends a minimal Messages API request.
Run `python examples/hello.py` with the API credentials configured above.

## GitHub Pages

In the repository's **Settings → Pages**, set **Build and deployment → Source**
to **GitHub Actions**. The [Pages workflow](.github/workflows/pages.yml) publishes
only `site/` when it changes on `main`. It can also be run manually from
**Actions** after the workflow is on `main`.

## Tests

Install the requirements as above, then run the suite without an API key.

```bash
python -m unittest discover -s tests -v
```

Claude Code loads [`CLAUDE.md`](CLAUDE.md) from the repository root and uses
the scoped instructions in [`.claude/rules/`](.claude/rules/).
