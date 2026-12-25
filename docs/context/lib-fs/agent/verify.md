# Verify @fjell/lib-fs 5.0.1

## Reproduce from source

[Baseline 5.0.1 at 0a0c2c0aad95](https://github.com/fjellgrunn/lib-fs/tree/0a0c2c0aad95726b12854fa537a1c7c0599caab7) · [Evidence file](https://github.com/fjellgrunn/lib-fs/blob/0a0c2c0aad95726b12854fa537a1c7c0599caab7/tests/operations/contained-create.test.ts)

Run source checks only from a clean, trusted checkout. An installed package may omit the test suite. Read the test file, fixtures, hooks and service requirements before running any commands. Installation may download dependencies and execute project build steps.

Use Node.js 24 and the source lockfile. Run npm test separately for broader coverage. Some full test scripts also run formatting or generate output.

```sh
npm ci
npx --no-install vitest run tests/operations/contained-create.test.ts
```

## Test the consumer separately

The following is a proposed application exercise. The linked source check covers one part of the problem. It cannot certify the consuming application.

1. Create two entries numbered 0 under different owners in a fresh temporary directory. Reopen the store and verify both contents.
2. **Observe success.** The two locations remain distinct after reopen and A's original value is readable.
3. **Break one assumption.** Race two creates for the same address with different amounts. Require a single winner and an unchanged winner on a subsequent duplicate.
4. **Check the boundary.** Test on the filesystem and process model you intend to use. Cross-process locking, crash recovery and network mounts require separate evidence.

Start with an assertion that fails for the intended reason. A missing tool, permission failure or skipped case cannot serve as that failure. Restore the correct implementation, repeat both checks and keep the failing fixture in the suite.

## Handoff

Report a directory-relative layout, the two results and the read after reopening. Discard only the test directory.

Record the revision, runtime, command, exit status and skipped services. Separate the observed baseline, the observed application result and what remains unverified. Stop when the version or surface differs from the one reviewed. Request an updated source reference before proceeding.

[Integration](use.md) · [Machine contract](../FJELL_AGENT.json)
