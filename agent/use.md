# Field Library in Project · books

Readers and coding agents need the same short path from a question to an executable claim. Pick the chapter that answers the current question.

## Check the fit

If the issue is solely a changed export, read the exact package declaration and its tests first.

Pin the edition and source revision together. A passage from an earlier edition cannot stand in for a current runtime check.

## Locate the implementation

Start at the root of the checked-out project. Match its revision to the consuming lockfile or the example's edition. The expected entry in the distributed project is `AGENTS.md`. If an older artifact has no guide, compare the version and revision with the [reference checkout](https://github.com/fjellgrunn/books/tree/f333a99d148fd0a18c543899f6da4f6b6f16add4). Use the matching guide as an external reference.

This project provides reference material. Follow the cited implementation to test a runtime claim.

## Start with the public surface

`scripts/lookup.py`, `docs/routes.json`

Run the local topic lookup with the selected question. Read only the relevant passage initially. Verify its command against the source revision in that edition and cite the chapter.

Find the relevant definitions in [the source map](api.md). Inspect [the source example or test](https://github.com/fjellgrunn/books/blob/f333a99d148fd0a18c543899f6da4f6b6f16add4/scripts/check.py) for concrete argument shapes. Confirm imports with the package's own exports. Avoid paths inside an implementation just because an example can reach them from its source checkout.

## Ask for a bounded change

Find a chapter by task and language. Identify one precondition, run its example from the documented revision and vary one input.

Keep application policy separate from what a library demonstrates. The example returns the documented result for the original case and a predicted result for the changed case. Confirm the counterexample in [the verification guide](verify.md) before enabling the change.

## Give the agent a starting point

In a project-aware coding tool such as Claude Code, point to the exact installed directory. In ChatGPT, share the contract file, public declarations or cited test, and a small synthetic input. Omit customer data and credentials. Without a runner, ask for a test and label its result as predicted.

> Read the installed books manifest and FJELL_AGENT.json or the attached copies. State the revision and one reason to skip this dependency. Find a chapter by task and language. Identify one precondition, run its example from the documented revision and vary one input. First propose a failing check. Change the parent while preserving local ID 0. If both reads select the same value, inspect the index before trusting the tutorial. Use only synthetic data. Ask before any external write or new service. Separate predictions from tests you actually ran. Cite the volume, chapter, URL, input, actual output and a remaining uncertainty a developer should review.

[Read the machine contract](../FJELL_AGENT.json) · [Open the workflow](SKILL.md)
