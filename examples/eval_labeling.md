# Ticket quality eval labels

`eval_gold.jsonl` contains **draft human-review labels** for a small subset of
`jira_tickets_sample.csv`. The labels were proposed from the ticket text
independently of `ticket_quality_results_sample.jsonl`. Review and edit the
labels before citing any scores in a portfolio or job application. The tickets are
synthetic, and this subset does not establish real-world model performance.

## Readiness

- `ready`: The ticket provides enough information to begin the stated work and
  check the expected outcome. An engineer may still make implementation choices.
- `needs_clarification`: The goal is bounded, but a specific product decision,
  reproduction detail, or expected outcome needs clarification before the
  ticket can be treated as implementation-ready.
- `not_ready`: The goal, scope, or expected behavior is too vague or unrealistic
  to plan implementation. It needs substantial rewriting or discovery.

A spike can be `ready` when its **research deliverables** are clear; the spike
does not need to know the answer before the research begins. Severity and
priority alone do not determine readiness.

## Acceptance criteria

- `missing`: No acceptance criteria are supplied, even if the description
  contains clues about expected behavior.
- `partial`: Some expected behavior is testable, but a material boundary or
  user-visible outcome remains unspecified.
- `sufficient`: The criteria provide meaningful, testable checks for the stated
  work. They do not have to anticipate every implementation detail.

Label readiness and acceptance criteria independently. For example, a
well-described bug can need clarification because its acceptance criteria are
missing. `DEMO-150` is deliberately a borderline case: if you consider its
limit and naming rules sufficient for implementation, relabel it and update
its reason rather than treating the initial label as ground truth.

## Scope of the evaluation

The gold set currently has 13 tickets: five `ready`, four
`needs_clarification`, and four `not_ready`. It measures agreement on two
categorical judgments, plus the coverage of valid results. It does **not**
measure explanation quality, factual grounding, usefulness to a real PM,
calibration of the clarity score, or behavior across production Jira data.
Keep the gold file separate from model results and do not adjust labels to
increase the score after seeing a disagreement; inspect the original ticket
and record the reason for any revision.
