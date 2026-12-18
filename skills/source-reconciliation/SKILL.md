---
name: source-reconciliation
description: Prepare evidence-backed updates to notes or structured records without overwriting human corrections. Use for checkpoint recovery, one-way snapshots and incremental refreshes.
---

# Reconcile a source with a destination

Choose the authority for each fact. Freeze the source cutoff and record the destination version before comparing values. Use only the fields needed for the named purpose.

- Keep observation time, source change time and last successful write time separate. A newer scan can confirm an older fact.
- Compare meaning after normalizing harmless formatting. Preserve explicit human edits, locks and unresolved conflicts. Missing data cannot authorize erasure.
- Prefer an append-only revision for a changed fact. For a structured record propose only differing, unlocked fields backed by newer evidence. Recheck the destination version before any separate approved application.
- Keep one resume boundary per destination. Walk in source order. Advance only through contiguous verified or unchanged items. Preserve later receipts to avoid repeated work.
- If a previous write has an uncertain outcome, reconcile the actual destination before considering another attempt.

Return a private comparison with changed fields, preserved fields, conflicts, safe boundary and first unresolved item. Exclude source records from shareable summaries.

**Simulated check** — Positions 4 and 6 are confirmed while position 5 has no readback. Resume at 5 even when the final row looks complete.
