# Scheduled tasks

Choose a trigger only after a manual dry run. Every time below is a fictional UTC example. No scheduler, account access or background job is included. A trigger starts a check. Only an independent observation can confirm its result.

## How to use the schedule

1. Pick one row and run its linked prompt with the simulated input. Inspect both a successful path and a failure.
2. Choose a single trigger. Use event delivery where it is reliable or one bounded polling window. Avoid enabling both for the same source without a shared deduplication key.
3. Set your own named time zone. Decide whether the local hour or elapsed interval should stay fixed when clocks change. Save a cutoff, overlap policy and maximum run count.
4. Separate the ability to read from the ability to act. Default to a private proposal. Check prior receipts before any retry.
5. Before enabling anything, define the first success check, stop condition and who reviews failures. A schedule change needs an explicit decision.

See the [run protocol](../frameworks/run-protocol.md) for late events, missing pages, overlapping runs and ambiguous receipts.

## Preview a trigger without scheduling anything

```sh
python3 playbook.py schedule maintenance-pass
python3 playbook.py schedule option-compare --start 2032-04-12
python3 playbook.py schedule request-gate
```

Each entry in [the catalog](../catalog.json) includes an `example_schedule` object. The preview assumes a fresh activation at midnight on a fictional UTC day, defaults to 2032-04-12 and examines seven days with an exclusive end. It prints the count and at most the first eight times. The first command gives five weekdays. The second stops after three checks. The third waits for a request with no invented firing time.

| Field | Use |
| --- | --- |
| `kind` | Calendar time, elapsed interval or event. |
| `at`, `days` | A 24-hour UTC time and a string of ISO weekday digits from 1 for Monday to 7 for Sunday. |
| `minutes` | A continuous interval from the first occurrence. The interval crosses midnight without resetting. |
| `max_runs` | A cap for a newly activated example. A live adapter must retain its count across restarts. |
| `event`, `alternative_event` | A signal or an alternative to the time trigger. Choose exactly one ingestion path for a source unless deduplication is shared. |
| `window_minutes`, `delay_minutes`, `lookback_days` | A limit, delay or query range. These values describe the adapter contract. |
| `prerequisite` | A condition that must be checked separately before work begins. |

The preview counts time slots only. It does not verify prerequisites, simulate event arrivals or guarantee a successful run. For a real deployment, define time-zone changes, missed-run recovery and stop conditions explicitly.

## Reading the evidence badges

These describe the underlying technique at the time of review. The examples are newly written analogues with simulated subjects. They do not describe a live installation.

- **Configured** — A corresponding trigger was visible as enabled at review. That alone says nothing about delivery.
- **Recorded** — A dated run, artifact or configuration supports the pattern. Current scheduling is unconfirmed.
- **Practice** — An operating note or a repeated decision rule supports this technique. It may be manual.
- **Paused** — An earlier configuration was recorded as paused. This is an optional exercise.
- **Finished** — A bounded check was recorded as finished or past its run limit. The example starts a fresh simulation.

## Messages and writing

| Exercise | Example trigger | Evidence |
| --- | --- | --- |
| [Draft a reply only when one is owed](../prompts/draft-reply.md) | On verified arrival, or poll every 90 minutes from 07:20 UTC | Configured |
| [Check a request before it enters a queue](../prompts/request-gate.md) | On a request event, with a 30-minute review window measured in UTC | Configured |
| [Watch for a substantive answer](../prompts/reply-watch.md) | On a matching reply, with a cutoff seven days after opening in UTC | Configured |
| [Turn an approved observation into a post preview](../prompts/post-review.md) | On an editorial review request, using UTC for version timestamps | Practice |
| [Compare responses on the same basis](../prompts/option-compare.md) | Daily at 12:20 UTC for three runs, then stop | Finished |

## Engineering and activity

| Exercise | Example trigger | Evidence |
| --- | --- | --- |
| [Verify a repository before onboarding it](../prompts/repo-intake.md) | On a proposed addition, or Tuesday at 09:40 UTC | Recorded |
| [Triage one reproducible defect at a time](../prompts/maintenance-pass.md) | Weekdays at 10:10 UTC, with one active implementation slot | Recorded |
| [Summarize continuous integration without stale passes](../prompts/ci-rollup.md) | After a run, or nightly at 22:35 UTC | Paused |
| [Separate installed versions from proposed upgrades](../prompts/dependency-drift.md) | Wednesday at 13:25 UTC | Paused |
| [Count changes once across repeated updates](../prompts/pr-digest.md) | Thursday at 16:10 UTC for the preceding seven days | Paused |
| [Check what an activity board actually proves](../prompts/activity-proof.md) | Daily at 08:35 UTC after the reporting window closes | Recorded |

## Apps and releases

| Exercise | Example trigger | Evidence |
| --- | --- | --- |
| [Define a website preview that can be checked](../prompts/launch-brief.md) | When a brief changes, before the next preview build in UTC | Practice |
| [Tie acceptance tests to one revision](../prompts/qa-gate.md) | After each candidate build, with test timestamps in UTC | Recorded |
| [Trace a change from review to a working feature](../prompts/release-proof.md) | One read-only check after a release request, using UTC for the cutoff | Configured |
| [Separate domain approval from an available site](../prompts/domain-proof.md) | One follow-up 45 minutes after an approved setup, using UTC | Finished |
| [Rehearse an app handoff with a second operator](../prompts/handoff-drill.md) | Before sign-off, with the rehearsal window recorded in UTC | Practice |
| [Check a delegated result once](../prompts/handoff-watch.md) | One follow-up at 14:15 UTC on the selected example day | Configured |

## Knowledge and planning

| Exercise | Example trigger | Evidence |
| --- | --- | --- |
| [Update a fact without erasing its history](../prompts/knowledge-update.md) | Daily at 08:05 UTC with a frozen source cutoff | Recorded |
| [Advance a checkpoint only across verified work](../prompts/checkpoint-review.md) | After each batch, with an example daily reconciliation at 09:05 UTC | Recorded |
| [Prepare one dated note when something changes](../prompts/note-snapshot.md) | Daily at 11:45 UTC after source reconciliation | Recorded |
| [Refresh a record without overwriting human edits](../prompts/field-refresh.md) | Daily at 15:35 UTC after a source export is complete | Recorded |
| [Write a weekly review from outcomes](../prompts/weekly-review.md) | Friday at 15:20 UTC for the week ending at that cutoff | Practice |
| [Choose up to three open priorities](../prompts/priority-list.md) | Monday at 08:25 UTC for a weekly planning session | Configured |
| [Turn new findings into a decision test](../prompts/discovery-brief.md) | Wednesday at 11:15 UTC or on a research review request | Recorded |
| [Estimate supplies from confirmed stock](../prompts/supply-plan.md) | Weekly on Tuesday at 17:25 UTC after a plan is selected | Configured |
| [Review promising opportunities without outreach](../prompts/opportunity-review.md) | Thursday at 14:40 UTC for a weekly review | Recorded |

[Back to the quick start](../README.md)
