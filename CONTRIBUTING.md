# Add a useful example

Start with one real decision that can be taught without revealing the underlying record. Write a new example with invented values. If the situation depends on restricted data, confidential implementation details or another author's text, leave it out.

## A complete change

1. Give the exercise a lowercase, hyphenated name. Explain the choice and the consequence of a wrong decision. Keep times illustrative and include a time zone.
2. Add a Markdown file under `prompts/` following the [reply gate](prompts/draft-reply.md). Use exactly one text fence with the input placeholder, then two JSON fences for the simulated input and reference outcome. Include a failure case, recovery and a way to verify the result.
3. Add an entry to [the catalog](catalog.json) and both the [prompt list](prompts/README.md) and [schedule list](scheduled-tasks/README.md). Link an original skill and a reviewer when they fit. Update counts and links.
4. Add a read-only handler in [the rules](rules.py). Validate complete inputs first. Reject unknown fields and malformed data. Test a success, a failure and a replay or stale case.
5. If editing the review desk, compare its displayed result to the matching Python exercise after every control changes. Check labels, narrow screens, the reset button and keyboard navigation.
6. Verify the full proposed file list and inspect a clean diff. Include only files whose rights and intended audience are clear. Use synthetic examples in issue descriptions, commit messages and review discussions too.

## Local checks

```sh
python3 -B playbook.py check
python3 -B -m unittest discover -s tests
python3 -B verify.py
```

The final check verifies the distributed snapshot. Once you have reviewed a changed file list, follow the manifest instructions in [the maintenance guide](maintenance/README.md) to prepare a replacement. Passing checks cannot establish permission to publish. Keep sensitive findings out of public issue trackers.

## Attribution

Create your own instructions and fixtures. If future material relies on an external public specification, cite its primary source and verify reuse terms independently. Do not paste third-party prompt text, implementation files or examples without explicit rights. Avoid adding a runtime dependency on a private document.

[Home](README.md)
