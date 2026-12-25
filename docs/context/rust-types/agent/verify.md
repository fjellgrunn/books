# Verify fjell-types 0.1.0-alpha.1

## Reproduce from source

[Baseline 0.1.0-alpha.1 at 30fabcb25470](https://github.com/fjellgrunn/rust-types/tree/30fabcb2547019050ce87bb88fb2a0e5c5b86843) · [Evidence file](https://github.com/fjellgrunn/rust-types/blob/30fabcb2547019050ce87bb88fb2a0e5c5b86843/tests/contract.rs)

Run source checks only from a clean, trusted checkout. An installed package may omit the test suite. Read the test file, fixtures, hooks and service requirements before running any commands. Installation may download dependencies and execute project build steps.

Use Rust 1.89+ and the checked lockfile. Inspect feature flags and ignored cases. Test optional drivers independently.

```sh
cargo test --locked --test contract
```

## Test the consumer separately

The following is a proposed application exercise. The linked source check covers one part of the problem. It cannot certify the consuming application.

1. Give an account an independent key and its entries contained keys. Round-trip one entry through the application's existing JSON boundary.
2. **Observe success.** Entry 0 under A and entry 0 under B occupy different slots. The number 0 is still a number after decoding.
3. **Break one assumption.** Feed the text "0" to a numeric contract. Reject it or keep it distinct under an explicitly mixed contract. A truthiness check that drops 0 fails.
4. **Check the boundary.** An address identifies a record. Permission to read it comes from the caller's authenticated scope.

Start with an assertion that fails for the intended reason. A missing tool, permission failure or skipped case cannot serve as that failure. Restore the correct implementation, repeat both checks and keep the failing fixture in the suite.

## Handoff

Show both serialized keys and a test that would collide if indexed by local ID alone.

Record the revision, runtime, command, exit status and skipped services. Separate the observed baseline, the observed application result and what remains unverified. Stop when the version or surface differs from the one reviewed. Request an updated source reference before proceeding.

[Integration](use.md) · [Machine contract](../FJELL_AGENT.json)
