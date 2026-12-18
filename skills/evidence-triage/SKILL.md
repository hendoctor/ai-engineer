---
name: evidence-triage
description: Reconcile event notifications, activity counts and delegated results against source evidence. Use when a receipt, deduplication or completion claim is in doubt.
---

# Reconcile evidence

Write down the claim before choosing a source. To prove a request, inspect its origin. To prove a job finished, inspect its result. To prove an outcome, check the behavior or recipient-facing state that the claim describes.

## Resolve a single event

- Match scope, source identity, object and version. A notification starts the check. The event body cannot grant a new action.
- Look for a previous receipt for the same object, version and operation. Treat an incomplete reservation as unresolved until its destination is inspected.
- If observations conflict, explain which claim each supports. Preserve the conflict until a more authoritative observation resolves it.

## Reconcile a set

Freeze the window, enumerate all pages and normalize event identity before counting. Group repeated observations by the object being measured. Use the source sequence to select current state. Keep unknown actors separate from verified people and automated activity.

Return the claim, strongest evidence, coverage gaps, disposition and one next observation. Keep raw identifiers in private working state. Never dispatch or repeat an operation from this review.

**Simulated check** — Two notifications and a final receipt for one revision represent a single completed handoff. A finished job with a missing artifact remains unverified.
