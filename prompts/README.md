# Runnable prompts

Each file has an instruction block, a synthetic JSON case and a reference decision. Copy the prompt into a tool-free session after inserting the input or print a filled prompt with `python3 playbook.py prompt draft-reply`. A human can also work through the rules directly.

The [reviewer prompts](../agents/README.md) start from ordinary language. These exercises start from structured observations. All schedules are illustrative. The [task catalog](../scheduled-tasks/README.md) explains the evidence badges.

## Messages and writing

- [Draft a reply only when one is owed](draft-reply.md) — `draft-reply`
- [Check a request before it enters a queue](request-gate.md) — `request-gate`
- [Watch for a substantive answer](reply-watch.md) — `reply-watch`
- [Turn an approved observation into a post preview](post-review.md) — `post-review`
- [Compare responses on the same basis](option-compare.md) — `option-compare`

## Engineering and activity

- [Verify a repository before onboarding it](repo-intake.md) — `repo-intake`
- [Triage one reproducible defect at a time](maintenance-pass.md) — `maintenance-pass`
- [Summarize continuous integration without stale passes](ci-rollup.md) — `ci-rollup`
- [Separate installed versions from proposed upgrades](dependency-drift.md) — `dependency-drift`
- [Count changes once across repeated updates](pr-digest.md) — `pr-digest`
- [Check what an activity board actually proves](activity-proof.md) — `activity-proof`

## Apps and releases

- [Define a website preview that can be checked](launch-brief.md) — `launch-brief`
- [Tie acceptance tests to one revision](qa-gate.md) — `qa-gate`
- [Trace a change from review to a working feature](release-proof.md) — `release-proof`
- [Separate domain approval from an available site](domain-proof.md) — `domain-proof`
- [Rehearse an app handoff with a second operator](handoff-drill.md) — `handoff-drill`
- [Check a delegated result once](handoff-watch.md) — `handoff-watch`

## Knowledge and planning

- [Update a fact without erasing its history](knowledge-update.md) — `knowledge-update`
- [Advance a checkpoint only across verified work](checkpoint-review.md) — `checkpoint-review`
- [Prepare one dated note when something changes](note-snapshot.md) — `note-snapshot`
- [Refresh a record without overwriting human edits](field-refresh.md) — `field-refresh`
- [Write a weekly review from outcomes](weekly-review.md) — `weekly-review`
- [Choose up to three open priorities](priority-list.md) — `priority-list`
- [Turn new findings into a decision test](discovery-brief.md) — `discovery-brief`
- [Estimate supplies from confirmed stock](supply-plan.md) — `supply-plan`
- [Review promising opportunities without outreach](opportunity-review.md) — `opportunity-review`

[Input limits](../frameworks/decision-contract.md) · [Home](../README.md)
