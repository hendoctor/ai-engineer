# Maintain a public collection without mirroring private work

A daily review can legitimately produce no commit. This directory contains a classifier and a fictional input. It runs locally, reads one object and prints a decision. It cannot contact a source, authenticate, schedule a task, create a branch or publish files.

## Try the classifier

```sh
python3 maintenance/plan.py
python3 maintenance/plan.py --stdin < maintenance/manifest.example.json
```

Both commands return `candidate` for `sample-review` and keep `sample-gate` unchanged. The repeated letters in the [example](manifest.example.json) stand in for hashes of fictional public material.

### Four decisions

| Status | When it applies | Follow-up |
| --- | --- | --- |
| `blocked` | Malformed data, incomplete coverage, wrong destination, stale baseline or unresolved previous result | Retain the last verified baseline. Resolve the specific problem before another comparison. |
| `review` | Removal, rename, changed boundary, uncertain rights, missing evidence, failed checks or inconsistent new material | Hold the entire batch. Record the smallest question requiring a reviewer. |
| `no_change` | Every item is byte-identical or an existing item differs only cosmetically, with all gates satisfied | Preserve approved bytes and publish nothing. Do not touch a freshness badge or add an empty commit. |
| `candidate` | At least one verified, meaningful addition or revision remains and no holds exist | Produce a private diff for review. This output grants no publication authority. |

Exit status is 0 for either clean classification, 1 for review and 2 for blocked. Inspect the JSON status before deciding what to do. A nonempty candidate array can coexist with a review hold.

## Example daily run

At **06:40 UTC** take one private snapshot of the approved indexes and task metadata. Freeze the cutoff. Keep all provenance, exclusions, run receipts and approvals with the operator, outside this repository. Keep one run in progress. A failure must never drop an earlier unresolved item.

1. **Confirm scope.** Match the intended owner, destination, visibility and last verified published revision. Compare the complete source set, including pagination. A missing source creates a coverage gap. Do not interpret lost access as a deletion.
2. **Classify privately.** Separate a running configuration, a recorded implementation, a paused exercise and a proposal. A tool listing, idea or file alone does not prove use. Look for a verified execution, an inspected implementation or a dated artifact showing the technique. A newly enabled trigger can establish configuration only.
3. **Select useful changes.** Ignore run counters, review dates, reordered pages and cosmetic edits. Deduplicate by public capability. Do not import reminders, transcripts, connector objects, raw prompts, task metadata or source histories. Set aside new techniques without supporting evidence.
4. **Write a clean example.** Start with an empty file. Invent the scenario, input and cadence. State its safeguards, expected output, recovery and one counterexample. Reproduce the example offline. Verify rights and inspect additions, removals and surrounding files.
5. **Classify the sanitized diff.** Build both complete snapshots using only the fields below. Include unchanged units on both sides. A public alias must reveal no connection to its private source. Keep actual manifests and source mappings outside the checkout.
6. **Review the exact change.** A reviewer checks the new text, filenames, code, histories, examples, rights and audience. New categories, changed authority, uncertain ownership and removals stay on hold. Check that a review request itself would reveal no restricted details. Keep unreviewed proposals off public branches, issues, build logs and pull requests.
7. **Reconcile separately.** After a separately authorized publication, reread the destination and compare the actual file list, revision and bytes to the approved result. Record the verified baseline privately. If the outcome is uncertain, inspect it before trying again. A changed baseline invalidates the earlier diff.

## Manifest fields

The input has exactly `schema` equal to 1, four boolean gates and the two complete arrays `published` and `proposed`. Duplicate names and extra fields are rejected. The file limit is 512 KiB and each array can contain up to 1,000 entries.

| Field | Meaning |
| --- | --- |
| `coverage_complete` | All approved sources have a known, complete boundary for this review. |
| `destination_verified` | The intended destination, account and audience match the review. |
| `baseline_matches` | The published content still matches the last verified baseline. |
| `previous_result_known` | There is no unresolved write, delivery or publication attempt. |
| `unit` | Stable public capability alias. Begin with a lowercase letter and use up to 50 lowercase letters, digits or hyphens in total. |
| `sha256` | Lowercase SHA-256 of approved or proposed **public bytes only**, never of a private source. |
| `implemented` | Evidence for the represented technique meets the review standard. This does not establish a current schedule. |
| `material` | The proposal adds useful behavior, coverage or a substantive correction. |
| `rights_clear` | The reviewer has established the right to share every proposed element. |
| `checks_pass` | Privacy, link, placeholder, behavior and reproduction checks passed. |
| `boundary_changed` | The audience, data scope, authority, category or risk changed. This always requires a separate review. |

Each published row has only `unit` and `sha256`. Each proposal adds the five booleans from `implemented` through `boundary_changed`. The classifier trusts these attestations. It does not verify them or protect raw input. Feed it only reviewed metadata. The manifest template belongs in the repository. The live comparison and source ledger do not.

For a single file, hash its exact bytes. For a multi-file unit, sort relative POSIX paths by UTF-8 bytes. For each path append the path bytes, a zero byte, its lowercase file hash in ASCII and a newline. Hash the concatenation. Keep a shared index or runner in its own unit so changes there cannot disappear inside a skipped example.

## Rehearse the stop conditions

Change one field in a private copy of the example. Set `coverage_complete` to false to block the run. Remove the first proposed row to force a review. Restore it and remove only the second proposed row to get no change. Change the first proposed digest while keeping `material` false. The approved bytes should remain untouched.

[Review protocol](../frameworks/run-protocol.md) · [Contributing](../CONTRIBUTING.md) · [Home](../README.md)

## Verify the file snapshot

`MANIFEST.sha256` is a separate integrity list for every distributed file except itself. It contains only public relative paths and hashes. The [example comparison](manifest.example.json) serves a different purpose and uses invented unit hashes.

Run `python3 -B verify.py` in a clean copy. Use LF line endings. The checker validates the documented local links, present skill headers, JSON examples, prompt fields, decision outcomes and a small set of common sensitive-data patterns. It skips interpreter caches and repository metadata. It cannot establish source ownership, detect all secrets or review a commit history.

After a deliberate edit, inspect the entire file list first. In a clean staging copy containing only reviewed files, run `python3 -B verify.py --propose` and compare the printed lines to the approved change. Keep the output private during review. Replace `MANIFEST.sha256` with the exact lines only after the comparison is approved, then run the normal check again. Never bulk-add a working directory or upload a local history. Verify the destination against the approved list independently.
