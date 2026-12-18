# AI Engineering

A field guide to building AI assistants that can explain **when to act, when to wait and how to check the result**.

A reply can be useful even when it should never leave the review queue. A build can pass while the site still serves yesterday’s version. The examples here turn those everyday decisions into reusable prompts, small skills and checks you can run offline.

**26 decision exercises** · **9 standalone skills** · **5 reviewer prompts** · **2 offline demos**

## Start in a minute

After downloading the files, open [the review desk](apps/review-desk/index.html) in a browser, or use Python 3.10 or later from the project root. No packages, accounts, model calls or background services are required.

```sh
python3 playbook.py run release-proof
```

The sample has a deployment receipt for `build-c`. The site still serves `build-b`.

```json
{
  "decision": "review",
  "reason": "release_gap",
  "result": {
    "stage": "served"
  }
}
```

The next useful check is which artifact the route serves. To see how a reviewer would explain that finding, print a complete fictional brief. To inspect the decision rules, print the structured prompt.

```sh
python3 playbook.py agent release
python3 playbook.py prompt release-proof
python3 playbook.py schedule maintenance-pass
python3 playbook.py list
python3 playbook.py check
```

The `agent` and `prompt` commands print text you can reuse in a tool-free review. The `run` command applies deterministic Python rules. The `schedule` command previews a fictional week or describes the event that would start a review. All inputs and outcomes are simulated. The exercises do not send messages, change accounts, schedule jobs or deploy code.

## Choose a starting point

| Goal | Start with | Try the failure case |
| --- | --- | --- |
| Prepare a reply without sending it | [Inbox reviewer](agents/correspondence.md) | [An earlier draft may exist](prompts/draft-reply.md) |
| Onboard a repository | [Intake check](prompts/repo-intake.md) | [A refreshed board has stale data](prompts/activity-proof.md) |
| Triage maintenance work | [Maintenance reviewer](agents/maintainer.md) | [A passing check belongs to another revision](prompts/ci-rollup.md) |
| Test a release | [QA surfaces](prompts/qa-gate.md) | [The wrong build is live](prompts/release-proof.md) |
| Launch and hand over an app | [Preview brief](prompts/launch-brief.md) | [A second operator needs an undocumented step](prompts/handoff-drill.md) |
| Keep a personal notebook current | [Knowledge curator](agents/curator.md) | [An earlier update has no receipt](prompts/checkpoint-review.md) |
| Plan the week | [Operating review](prompts/weekly-review.md) | [A finished job has no verified artifact](prompts/handoff-watch.md) |
| Compare research or options | [Decision research](skills/decision-research/SKILL.md) | [A comparison omits setup time](prompts/option-compare.md) |
| Maintain a public collection | [Daily comparison](maintenance/README.md) | [A source is missing or rights are unclear](maintenance/manifest.example.json) |

## Catalog

| Area | What you can take away |
| --- | --- |
| [Skills](skills/README.md) | Focused procedures for writing, evidence review, software changes, release checks, planning and research. |
| [Agents](agents/README.md) | Five roles with ready-to-use briefs, example answers, boundaries and counterexamples. |
| [Frameworks](frameworks/README.md) | Decisions, approval boundaries, checkpoint recovery and an evaluation rubric. |
| [Scheduled tasks](scheduled-tasks/README.md) | All 26 example triggers with UTC defaults and the evidence behind each technique. |
| [Prompts](prompts/README.md) | Copyable instructions, fictional JSON input, expected result and a variation for every exercise. |
| [Apps](apps/README.md) | An interactive desk, a replay lab and four worked paths for combining the pieces. |
| [Maintenance](maintenance/README.md) | A local classifier for no change, candidate, review or blocked. |
| [Machine-readable catalog](catalog.json) | Stable exercise names, groups, example triggers and companion files. |

## Replay an uncertain result

```sh
python3 -B -m apps.replay_lab
```

Six fictional deliveries create one in-memory preview. The fourth step loses confirmation. The fifth inspects the existing entry, and the sixth recognizes a duplicate. The [replay walkthrough](apps/README.md) shows how to test a conflict without connecting a real mailbox.

## Make one change

Print a simulated case and edit one field in a separate scratch file. Pass it back on standard input. The [input guide](frameworks/decision-contract.md) includes a complete example.

```sh
python3 playbook.py sample checkpoint-review
python3 playbook.py sample checkpoint-review | python3 playbook.py run checkpoint-review --stdin
python3 -B -m unittest discover -s tests
python3 -B verify.py
```

## What the examples establish

These are original teaching examples based on recurring workflows, recorded implementations, manual practices and historical checks. The [evidence badges](scheduled-tasks/README.md) describe the basis for each technique. No badge promises that a service is currently delivering results. The names, numbers, times, data and outputs are fictional.

The collection contains no provider skill packages or private source files. Keep real records, credentials, provenance and approval receipts out of the checkout. A proposed action still needs an independent decision from its owner. For improvements, start with [the contribution guide](CONTRIBUTING.md).
