# Apps and practice paths

## Review desk

After downloading the project, open [the local review desk](review-desk/index.html) from its folder with `desk.css` and `desk.js` beside it. A repository browser may show the HTML as source. Open the downloaded file in a browser with local JavaScript enabled. There is no server, login or data connection.

Choose Release, Checkpoint or Reply. Each starts with the same fictional example as the corresponding Python exercise. Change a field, inspect the reference decision and expand the input panel to compare it with the command-line version. Switching exercises restores the initial case.

| Try this | What you should see |
| --- | --- |
| On Release, choose build-c as the served revision and mark the feature test untested. | The version gap closes. A behavior check remains open. |
| On Checkpoint, confirm item 6 and remove item 5. | The next check returns to item 5. |
| On Reply, mark the prior draft uncertain. | The reviewer must inspect the destination before proceeding. |

The desk offers only fixed sample choices. It has no text entry, storage or outgoing requests. The command-line runner covers all exercises, including variants unavailable in the desk.

## Event replay lab

Run `python3 -B -m apps.replay_lab` from the project root. The [source](replay_lab.py) models a single reviewer, an in-memory queue and a separate receipt ledger. It uses the same [draft decision](../prompts/draft-reply.md) as the desk. All state disappears on exit.

| Step | Input | Decision | Total insertions |
| --- | --- | --- | --- |
| 1 | Different mailbox | Reject the scope | 0 |
| 2 | Older version | Reject the event | 0 |
| 3 | Existing draft | Preserve the draft | 0 |
| 4 | New question with an interrupted acknowledgment | Hold an unresolved receipt | 1 |
| 5 | Same event | Verify the stored preview | 1 |
| 6 | Another delivery | Reuse the confirmed result | 1 |

The fourth step creates a queue item but loses its confirmation. Try inserting a manual edit between steps four and five. The following local exercise keeps the edited value and returns `review_conflict`.

```python
from dataclasses import replace
from apps.replay_lab import Event, ReviewLab

lab = ReviewLab()
event = Event("demo", "size", 2)
assert lab.handle(event, pause_after_insert=True) == "uncertain"
key = (event.box, event.thread)
lab.queue[key] = replace(lab.queue[key], text="Updated by the reviewer.")
assert lab.handle(event) == "review_conflict"
assert lab.queue[key].text == "Updated by the reviewer."
assert lab.queue_insertions == 1
```

An earlier pending version blocks a new one. The separate `reconcile_earlier` check can verify its historical receipt without making the old preview current. The [replay tests](../tests/test_replay.py) also cover a missing destination entry.

The sample deliberately uses one worker with no persistent store. A production adapter would need a durable claim, an atomic uniqueness constraint, independent readback and a recovery policy for lost acknowledgments. An in-memory map cannot guard against two workers or a process restart. See the [run protocol](../frameworks/run-protocol.md).

## Inbox assistant

1. Start with [a fictional conversation](../agents/correspondence.md). Draft one useful answer from the supplied facts.
2. Inspect the proposed text using [reply review](../skills/reply-review/SKILL.md). Check every statement and confirm the audience before treating a line as approved.
3. Run the [reply gate](../prompts/draft-reply.md). Change the route or existing draft state to see why a useful answer might stay private.
4. For a separate inbound request, run the [request gate](../prompts/request-gate.md). Replay it with a pending state. Record why waiting is safer than repeating the action.

A minimal real interface would have a read-only source pane and a proposed-text pane. It would show the precise current audience and version separately from the proposed body. A send control would require a fresh review of the exact saved content. The sample provides no such control.

## Project intake and maintenance

Use [repository intake](../prompts/repo-intake.md) to verify the target, [maintenance triage](../prompts/maintenance-pass.md) to avoid duplicate work and [continuous integration](../prompts/ci-rollup.md) to inspect the current revision. Keep project activity in a separate [activity view](../prompts/activity-proof.md).

A practical board has four columns. **Awaiting evidence** holds a specific missing observation. **Ready for review** shows the smallest supported next step. **Under review** has one owner and an identified version. **Verified** links to the observed result within the authorized context. A project with only a configured job does not belong in Verified.

## Personal knowledge notebook

Combine the [curator](../agents/curator.md), [field comparison](../prompts/field-refresh.md) and [dated snapshot](../prompts/note-snapshot.md). Keep one current index, dated notes and a short decision log. A private index might have a topic, last verified observation, effective date, evidence reference and next check. A dated note can point to the current topic without replacing it.

For a dry run use the fictional guide in the curator brief. Keep its protected heading, add the observed preview status and hold the checkpoint at the earliest missing receipt. Run the [weekly review](../prompts/weekly-review.md) to decide what deserves follow-up. A public example should be independently written from scratch.

## Website and app launch

Start with a two-route preview and a harmless main action. The [brief](../prompts/launch-brief.md) identifies incomplete routes. The [QA gate](../prompts/qa-gate.md) tests the candidate across the required surfaces. [Release evidence](../prompts/release-proof.md) connects the reviewed change to the served build. [Domain evidence](../prompts/domain-proof.md) checks that the connection reaches the intended site. The [handoff drill](../prompts/handoff-drill.md) tests independent maintenance.

One practical failure test is to serve the previous preview after a successful build. The reviewer should report the mismatch and preserve the existing release. The previous operator must still be able to restore the preview.

[All exercises](../scheduled-tasks/README.md) · [Home](../README.md)
