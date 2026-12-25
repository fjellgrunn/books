# Verify @fjell/validation 5.0.2

## Reproduce from source

[Baseline 5.0.2 at a6d3e15d3671](https://github.com/fjellgrunn/validation/tree/a6d3e15d36719fb4db6f99672be3842fd85e641e) · [Evidence file](https://github.com/fjellgrunn/validation/blob/a6d3e15d36719fb4db6f99672be3842fd85e641e/tests/KeyValidator.test.ts)

Run source checks only from a clean, trusted checkout. An installed package may omit the test suite. Read the test file, fixtures, hooks and service requirements before running any commands. Installation may download dependencies and execute project build steps.

Use Node.js 24 and the source lockfile. Run npm test separately for broader coverage. Some full test scripts also run formatting or generate output.

```sh
npm ci
npx --no-install vitest run tests/KeyValidator.test.ts
```

## Test the consumer separately

The following is a proposed application exercise. The linked source check covers one part of the problem. It cannot certify the consuming application.

1. Add validation before the adapter is called. Include a child of a statement inside an account, with two different kinds of parent.
2. **Observe success.** A key whose nearest location is the statement and whose next location is the account reaches the reader once.
3. **Break one assumption.** Reverse the two locations while retaining all values. Check that the reader call count stays zero for the rejected input.
4. **Check the boundary.** A structurally valid key may still be outside the principal's scope. A separate authorization decision is required.

Start with an assertion that fails for the intended reason. A missing tool, permission failure or skipped case cannot serve as that failure. Restore the correct implementation, repeat both checks and keep the failing fixture in the suite.

## Handoff

Return the malformed fixture, the rejection category and counts from the fake reader.

Record the revision, runtime, command, exit status and skipped services. Separate the observed baseline, the observed application result and what remains unverified. Stop when the version or surface differs from the one reviewed. Request an updated source reference before proceeding.

[Integration](use.md) · [Machine contract](../FJELL_AGENT.json)
