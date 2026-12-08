# Jira ticket-quality evaluation findings

The saved predictions match the draft readiness labels on 8 of 13 synthetic
tickets and the acceptance-criteria labels on 10 of 13. All 13 were scored.
These five disagreements were reviewed against the original ticket text and the
labeling rubric. The scores describe agreement on this draft set. They do not
establish real-world performance or measure the effect of a prompt change.

## DEMO-102 · Password reset via email

Gold is `ready` and `sufficient`. The prediction is
`needs_clarification` and `partial`. The ticket gives testable rules for
generic confirmation, 30-minute expiry, single use, session invalidation, and
safe link errors. That supports the draft judgment under the rubric. The
prediction flags policy gaps around unregistered and unverified accounts,
password rules, and abuse limits. Whether those gaps block work depends on
which authentication policies are already established.

**PM follow-up.** Which existing password and throttling policies apply, and
what should unregistered or unverified users see when requesting a reset?

## DEMO-104 · Duplicate checkout charge

Gold is `ready` and `sufficient`. The prediction is
`needs_clarification` and `partial`. The ticket specifies a timeout and
retry scenario, staging with sandbox cards, an at-most-one-charge check for a
reused key, webhook reconciliation, and regression tests. The prediction
asks how to handle a provider/local state mismatch and whether to remediate
a charge that already happened.

**PM follow-up.** Which state is authoritative when reconciliation finds a
mismatch? Is refunding an existing duplicate part of this fix?

## DEMO-120 · REST versus GraphQL research spike

Gold is `ready` and `sufficient`. The prediction is
`needs_clarification` and `partial`. The research has a bounded subject
(the mobile catalog) and a checkable deliverable (a two-page decision record
with a benchmark plan, alternatives, risks, effort, and open questions). The
rubric allows a spike to start with unresolved research questions. The
prediction raises a legitimate scope question about whether the team should
execute benchmarks as part of the spike.

**PM follow-up.** Should the spike deliver a benchmark plan or measured
results as well? Who reviews the decision record and what timebox should the
team use?

## DEMO-124 · Duplicate email notifications

Gold is `needs_clarification`. The prediction is `not_ready`. Both
call the acceptance criteria `missing`. The reported duplicate send for a
single event gives support a bounded investigation. The prediction treats
missing event IDs and reproduction steps as a barrier to starting reliable
engineering work. The draft label assumes support can supply a concrete example.

**PM follow-up.** Can support provide a sanitized event ID, timestamp, and
notification type? Should the fix verify at most one send per event and
recipient?

## DEMO-143 · Attachments in comments

Gold is `needs_clarification`. The prediction is `not_ready`. Both
call the acceptance criteria `missing`. The feature names where files can
be attached and sets a five-file cap per comment. The draft label treats size
and type restrictions as bounded product decisions. The prediction treats
those pending decisions and the lack of pass/fail checks as blockers to
implementation.

**PM follow-up.** Which types and size limits should apply, and what should users
see when a file fails validation or they try to add a sixth attachment?

Review the [synthetic tickets](jira_tickets_sample.csv),
[saved predictions](ticket_quality_results_sample.jsonl),
[draft labels](eval_gold.jsonl), and [labeling rubric](eval_labeling.md).
