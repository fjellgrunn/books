# Verify fjell-lib 0.1.0-alpha.1

## Reproduce from source

[Baseline 0.1.0-alpha.1 at a312afbd9ae3](https://github.com/fjellgrunn/rust-lib/tree/a312afbd9ae31ae1521e5e6417519af0c1c408ea) · [Evidence file](https://github.com/fjellgrunn/rust-lib/blob/a312afbd9ae31ae1521e5e6417519af0c1c408ea/tests/contract.rs)

Run source checks only from a clean, trusted checkout. An installed package may omit the test suite. Read the test file, fixtures, hooks and service requirements before running any commands. Installation may download dependencies and execute project build steps.

Use Rust 1.89+ and the checked lockfile. Inspect feature flags and ignored cases. Test optional drivers independently.

```sh
cargo test --locked --test contract
```

## Test the consumer separately

The following is a proposed application exercise. The linked source check covers one part of the problem. It cannot certify the consuming application.

1. Put a policy on a write. Use one permitted amount change and one request outside the writable scope. Count calls below the policy.
2. **Observe success.** The permitted request reaches storage once and the result has the original full address.
3. **Break one assumption.** Deny an otherwise well-formed request. No write or success notification may escape. Overlap requests for A and B to expose shared context.
4. **Check the boundary.** A post-write failure can occur after persistence. Decide how the caller reconciles that state before attempting another mutation.

Start with an assertion that fails for the intended reason. A missing tool, permission failure or skipped case cannot serve as that failure. Restore the correct implementation, repeat both checks and keep the failing fixture in the suite.

## Handoff

Report ordering, storage-call counts and the authoritative value after each attempt.

Record the revision, runtime, command, exit status and skipped services. Separate the observed baseline, the observed application result and what remains unverified. Stop when the version or surface differs from the one reviewed. Request an updated source reference before proceeding.

[Integration](use.md) · [Machine contract](../FJELL_AGENT.json)
