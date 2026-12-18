# Run a bounded review

Consider a reader who sends a question twice. A notification arrives, the conversation changes, and a poller sees a second copy. The outcome should depend on the latest verified question and the current draft state. The number of notifications should not matter.

## Establish the boundary

Define the single purpose, the allowed source, the intended destination and the maximum action. Prefer read-only review. Confirm the active account when an adapter is involved. A permission to read an inbox cannot authorize a reply, a change to an unrelated system or use of another audience's context.

For an event, resolve the original object. For a poll, freeze a cutoff and read from the last complete boundary with a small overlap. Record the time zone, expected delay and maximum pages. An incomplete window must remain incomplete on the next run.

## Keep a minimal private ledger

For each operation retain a scoped object alias, a source version, an operation kind, the observed state and any verified receipt. Keep the mapping, retention rules and access controls outside public material. Do not store message bodies in an operational ledger.

| Observation | Safe response |
| --- | --- |
| A duplicate notification resolves to a completed version | Reuse the verified result without another action. |
| Another worker holds the operation | Leave it alone and inspect later if required. |
| A write timed out | Inspect the destination. A timeout cannot establish that nothing happened. |
| A human edited the proposed destination | Discard the stale proposal and compare the new version. |
| An earlier item has no readback | Retain later receipts and resume at the first gap. |
| A finite watch reaches its cutoff | Stop the watch and record what remains unknown. |
| The target or audience changes | Stop and obtain scope for the new target before proceeding. |

## One possible implementation

The following pseudocode describes an adapter design. The included tools never connect to a service.

```text
freeze the authorized scope and source window
verify source identity and destination identity
for each page up to the configured limit
    resolve the latest object and version
    if a matching result is certain, reuse its receipt
    if the result is uncertain, inspect the destination and stop that item
    evaluate a proposal using only the required fields
    record a private disposition and the smallest unresolved question
stop at the earliest missing item or page
advance each destination only through its own verified prefix
```

When a separately authorized writer exists, reserve a unique operation key before starting. Recheck the approved version, exact action, recipient or target and content immediately before applying it. A delayed worker must be unable to use a superseded reservation. Inspect the result to confirm both identity and content. A successful submission alone cannot prove receipt.

## Example run log

All values below are fictional. A reader has authorized a private proposal only.

| UTC | What happened | What can be claimed |
| --- | --- | --- |
| 08:12 | A notification arrived for the sample conversation | A check may be needed. |
| 08:13 | The current question was verified | A proposed answer can be prepared. |
| 08:14 | A second worker found an existing unsent draft | Recheck before presenting a new proposal. |
| 08:15 | The draft was matched to the same question | Skip the duplicate. The draft remains unsent. |

## When to notify

Use the alert policy agreed for this particular workflow. A material blocker, a new decision or a verified change may justify a private notice. Deduplicate by question and version. A quiet run is different from a missed run. If non-start detection matters, compare expected and observed runs through a separately authorized monitor.

[Checkpoint exercise](../prompts/checkpoint-review.md) · [Daily comparison](../maintenance/README.md) · [Home](../README.md)
