# Choose a reviewer

Use one role for an end-to-end judgment. Each file has a complete prompt, a fictional brief, an example response and a deliberate change to test. Printing a prompt runs no model. A human can evaluate it with the same rubric.

| Role | Best use | Render a brief |
| --- | --- | --- |
| [Correspondence reviewer](correspondence.md) | Use when one incoming question needs a response or a decision to withhold one. A draft is the furthest this role goes. | `python3 playbook.py agent correspondence` |
| [Maintenance reviewer](maintainer.md) | Use when a small change may have introduced a defect. Start with the smallest reproducible case, then propose a regression test and a focused patch. | `python3 playbook.py agent maintainer` |
| [Release reviewer](release.md) | Use to answer a concrete release question, such as whether a change is available and works on a target device. | `python3 playbook.py agent release` |
| [Knowledge curator](curator.md) | Use for a small change to a knowledge base and a separate notebook. Preserve the source history and resume each destination independently. | `python3 playbook.py agent curator` |
| [Planning coordinator](operator.md) | Use at a weekly cutoff or after a delegated job reports completion. Choose one next decision with a clear owner and an observable finish. | `python3 playbook.py agent operator` |

## When two roles need the same work

Pass one versioned finding to the next reviewer. Include the question, the strongest verified observation, the remaining gap and the action boundary. Keep the original source with its authorized owner. If a review touches several systems, name one writer per destination and get approval before assigning any change.

In a simulated handoff the maintenance reviewer can identify a two-row filter defect, then the release reviewer checks a specific repaired candidate against that two-row input. Until a repair exists, the second reviewer has only a proposal.

[Choose a skill](../skills/README.md) · [All exercises](../scheduled-tasks/README.md) · [Home](../README.md)
