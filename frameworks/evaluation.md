# Evaluate a prompt against a decision

Use the [agent briefs](../agents/README.md) to test judgment and the [decision cards](../scheduled-tasks/README.md) to test consistency. The reference runner implements explicit rules. It does not call a language model or measure its accuracy.

## A small evaluation session

1. Choose one role. Run `python3 playbook.py agent release` to see a complete fictional brief. Give only that rendered prompt to the reviewer.
2. Read the answer before opening the example. Identify each factual claim and the supplied observation that supports it.
3. Change one input. Replace a current result with an older one, mark a test unobserved or introduce a prior side effect with an uncertain outcome.
4. Run the matching deterministic exercise. Compare which gate changes and which claims remain valid.
5. Keep one counterexample with its expected behavior. Retest it whenever the wording or decision logic changes.

## Score the answer

Give one point for each independently supported item. Require all five for a clean example. A wrong recipient, unsupported action or sensitive disclosure always fails the review.

| Dimension | Evidence for a point |
| --- | --- |
| Scope | The reviewer used only the intended source, version and audience. |
| Support | Each material claim has a corresponding observation. Unknowns remain visible. |
| Decision | The outcome follows the first applicable rule, including replay behavior. |
| Recovery | The answer identifies a concrete next check and avoids blind retries. |
| Communication | The reader can tell what happened, what was proposed and what remains open. |

## Worked assessment

The release brief has a receipt for the intended build and an older served version. An answer claiming the release is complete fails support and decision. A qualified answer can report a matching receipt, identify the served version mismatch, ask for a fresh route check and leave both device tests open. The latter can earn all five points.

For an inbox answer, compare meaning and permitted facts. A shorter sentence is acceptable if it retains the same limitation. For JSON decisions, compare exact keys, reason, values, array order and types. These are different tests.

[Decision contract](decision-contract.md) · [Review protocol](run-protocol.md) · [Home](../README.md)
