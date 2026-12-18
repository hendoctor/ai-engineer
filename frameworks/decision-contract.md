# Decision contract

A reviewer can reason about an open question. A decision check works on a narrower set of observations. It cannot infer that a checkbox is true. Whoever prepares the input must verify it.

## How to prepare a case

1. Start with `python3 playbook.py sample draft-reply` or the JSON block in any [exercise](../scheduled-tasks/README.md). Keep the field names and JSON types. Use fictional values throughout.
2. Identify the observation behind each field. For example, a poller's successful connection establishes reachability. It cannot establish that the last page was read, that a thread is current or that nobody else drafted a reply.
3. Represent uncertainty explicitly where the exercise defines an unknown state. A missing observation is grounds to block. Do not map an unknown hazard to a reassuring false or an unobserved success to true.
4. Run the offline reference and compare it to a reviewer's proposed decision. Check the outcome, reason and payload separately.

## Result

The top-level JSON object always has three fields.

| Field | Meaning |
| --- | --- |
| `decision` | One of the four states below. |
| `reason` | A stable code for the first applicable rule in that exercise. |
| `result` | The requested evidence, proposed text or comparison. Empty when no payload is appropriate. |

| Decision | Operator response |
| --- | --- |
| `propose` | Review the proposed text, observation or plan. The result carries no authority to act. |
| `review` | Resolve the named problem, such as an untested surface or protected edit. |
| `skip` | No new action for this check. The reason distinguishes a duplicate from waiting or an empty result. |
| `blocked` | The basic evidence, scope or input is inadequate. Recover the missing prerequisite before proceeding. |

## Input limits

These constraints keep the exercises small and comparable. They do not sanitize a private record for publication.

- Pass one UTF-8 JSON object, up to 65,536 bytes through standard input. Use exact keys. Duplicate keys, unexpected fields and nulls are invalid. Submit real JSON booleans. Strings such as `"false"` are invalid as flags.
- Lists contain at most 100 items. Use unique aliases wherever the card requires them. Matching activity events can repeat only when every field agrees.
- An alias starts with a lowercase English letter and contains up to 40 lowercase letters, digits or hyphens in total. Reserve `unknown` for a field that explicitly supports it.
- Plain draft and post lines allow 1 to 240 characters with at least one English letter, no leading or trailing space, and only English letters, digits, spaces, periods, commas, exclamation marks, question marks, parentheses, straight apostrophes and hyphens. This narrow exercise format is intentionally limited.
- Use integers from 0 through 1,000,000 unless a card narrows the range. Positive integers start at 1. Each stable version component accepts at most six decimal digits. Dates must be valid calendar days written as `YYYY-MM-DD`.
- The Python runner validates the full shape before applying the numbered rules. Invalid input returns `blocked` with reason `invalid_input` and exits with code 2. A valid case, including one blocked by a rule, exits with code 0. Read the JSON decision to decide what it means.

## Try a counterexample

Use the built-in simulator, then pass a second fictional example through standard input.

```sh
python3 playbook.py run checkpoint-review
python3 playbook.py run checkpoint-review --stdin <<'JSON'
{
  "destination": "notes",
  "baseline": 4,
  "cutoff": 7,
  "items": [
    {"position": 5, "state": "verified"},
    {"position": 6, "state": "verified"},
    {"position": 7, "state": "unchanged"}
  ]
}
JSON
```

The original example stops at position 5. The second can propose 7 because position 6 has now been confirmed. The runner prints a decision without writing a checkpoint.

The shell example uses a POSIX here-document. On other shells, save just the fictional JSON outside the checkout and pipe its contents into the same command with `--stdin`.

[Run protocol](run-protocol.md) · [Home](../README.md)
