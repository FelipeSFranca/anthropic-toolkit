# Anthropic Toolkit

This repository is a learning and portfolio project: small Python examples of
Claude features applied to software-delivery work. Favor code a project manager
or AI developer can read and run independently over a general framework.

## Repository map

- `examples/hello.py`: minimal Messages API request.
- `examples/batch.py`: submit and retrieve Jira ticket-quality analyses with the
  Messages Batches API.
- `examples/report.py` and `examples/templates/report.html`: create an HTML
  report from batch results.
- `examples/jira_tickets_sample.csv`: synthetic Jira tickets.
- `examples/ticket_quality_results_sample.jsonl`: saved synthetic predictions.
- `site/index.html` and `site/ticket-readiness/index.html`: public landing page
  and curated synthetic report. The Pages workflow uploads only `site/`.
- `examples/eval.py`: compare saved results with draft gold labels offline and
  print coverage, accuracy, disagreements, and reasons for unscored tickets.
- `examples/eval_gold.jsonl` and `examples/eval_labeling.md`: draft labels and
  rubric for the offline evaluator. Review labels against the ticket CSV and
  never change them merely to improve an evaluation score.
- `examples/eval_findings.md`: review of the sample disagreements and PM
  follow-up questions.
- `tests/`: standard-library `unittest` tests that run without API calls.

## Working in this repo

- Read the relevant example, its test, and the README before changing behavior.
- Keep each new module focused on one practical problem and its AI concept.
  Prefer a small, runnable script with a CLI over shared infrastructure.
- Preserve existing CLI commands and file formats unless the task asks to
  change them. Use synthetic data for demonstrations. Keep real input CSVs
  in ignored `private_data/` and normal run artifacts in ignored `outputs/`.
  Never commit real Jira data or credentials.
- Run `python -m unittest discover -s tests -v` after code changes. Run the
  affected example when it can be done without an API call. State clearly when
  a live API example was not run.
- Show the changed files, behavior, and test results for review. Do not create
  commits or push changes unless the user explicitly asks for it.

## Reference sources

- Start with a relevant recipe from the official
  [Claude Cookbooks](https://github.com/anthropics/claude-cookbooks).
- Check current API behavior and Claude Code configuration against the
  [official documentation](https://code.claude.com/docs/en/overview) and the
  installed SDK before using a recipe. Cookbooks illustrate patterns; adapt
  them to this repo rather than copying an entire notebook.
- When borrowing a specific pattern, identify the cookbook example in the
  explanation or documentation so it can be checked later.

## Claude Code layout

- `.claude/rules/`: file-scoped instructions for examples and tests.
- Future deterministic hooks belong in `.claude/settings.json` with scripts in
  `.claude/hooks/`. Add them only for a specific behavior and test their scope.
- Future reusable project subagents belong in `.claude/agents/`. Define one
  only when a repeated workflow benefits from a separate role or context.
- Personal settings belong in `.claude/settings.local.json`, which is ignored
  by Git. Keep API keys in the ignored `.env`, never in instructions or settings.
