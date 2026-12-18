# How the parts fit

A **skill** teaches a repeatable judgment. A **reviewer** uses one or more judgments to answer a specific question. A **decision check** turns a small set of observations into a predictable result. A **trigger** decides when to ask the question again.

| Need | Start here | Test the idea |
| --- | --- | --- |
| Convert an observation into a safe proposal | [Decision contract](decision-contract.md) | [Reply draft](../prompts/draft-reply.md) |
| Handle a retry or a missing page | [Run protocol](run-protocol.md) | [Checkpoint](../prompts/checkpoint-review.md) |
| Judge a generated answer | [Evaluation guide](evaluation.md) | [Release reviewer](../agents/release.md) |
| Keep a public collection current | [Incremental review](../maintenance/README.md) | [Example manifest](../maintenance/manifest.example.json) |

## Worked chain

A simulated reader asks whether the sample works without an account. The [correspondence reviewer](../agents/correspondence.md) drafts an answer from approved facts. A person checks the wording. The [reply gate](../prompts/draft-reply.md) then checks whether there is already an answer or a draft. If the conversation changed during review, the earlier text is held back.

A useful system can discard a perfectly good answer when the circumstances change. The reviewer writes, the decision check tests the current conditions and the owner decides whether any action should follow.

[Home](../README.md)
