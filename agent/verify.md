# Verify books

## Reproduce from source

[Baseline f333a99d148f](https://github.com/fjellgrunn/books/tree/f333a99d148fd0a18c543899f6da4f6b6f16add4) · [Evidence file](https://github.com/fjellgrunn/books/blob/f333a99d148fd0a18c543899f6da4f6b6f16add4/scripts/check.py)

Run source checks only from a clean, trusted checkout. An installed package may omit the test suite. Read the test file, fixtures, hooks and service requirements before running any commands. Installation may download dependencies and execute project build steps.

Read the returned passage and run its example from the same edition. The lookup alone checks no application behavior.

```sh
python3 scripts/lookup.py
python3 scripts/lookup.py identity --include-text
```

## Test the consumer separately

The following is a proposed application exercise. The linked source check covers one part of the problem. It cannot certify the consuming application.

1. Find a chapter by task and language. Identify one precondition, run its example from the documented revision and vary one input.
2. **Observe success.** The example returns the documented result for the original case and a predicted result for the changed case.
3. **Break one assumption.** Change the parent while preserving local ID 0. If both reads select the same value, inspect the index before trusting the tutorial.
4. **Check the boundary.** Pin the edition and source revision together. A passage from an earlier edition cannot stand in for a current runtime check.

Start with an assertion that fails for the intended reason. A missing tool, permission failure or skipped case cannot serve as that failure. Restore the correct implementation, repeat both checks and keep the failing fixture in the suite.

## Handoff

Cite the volume, chapter, URL, input, actual output and a remaining uncertainty a developer should review.

Record the revision, runtime, command, exit status and skipped services. Separate the observed baseline, the observed application result and what remains unverified. Stop when the version or surface differs from the one reviewed. Request an updated source reference before proceeding.

[Integration](use.md) · [Machine contract](../FJELL_AGENT.json)
