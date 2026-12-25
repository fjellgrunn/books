# Verify fjell-store-codec 0.1.0

## Reproduce from source

[Baseline 0.1.0 at 76282c99f10e](https://github.com/fjellgrunn/rust-store-codec/tree/76282c99f10e72a7dcf1d3153a267ee9643e9eec) · [Evidence file](https://github.com/fjellgrunn/rust-store-codec/blob/76282c99f10e72a7dcf1d3153a267ee9643e9eec/tests/codec.rs)

Run source checks only from a clean, trusted checkout. An installed package may omit the test suite. Read the test file, fixtures, hooks and service requirements before running any commands. Installation may download dependencies and execute project build steps.

Use Rust 1.89+ and the checked lockfile. Inspect feature flags and ignored cases. Test optional drivers independently.

```sh
cargo test --locked --test codec
```

## Test the consumer separately

The following is a proposed application exercise. The linked source check covers one part of the problem. It cannot certify the consuming application.

1. Encode the same entry number in two scopes. Decode each packet with its expected address, then compare complete Items and reference order.
2. **Observe success.** The encoded identities differ between scopes and each verified packet reconstructs exactly one original.
3. **Break one assumption.** Exchange the bodies while keeping both addresses fixed. Fail the read before returning either body to the application.
4. **Check the boundary.** Encoding is reversible. Treat addresses as sensitive and do not infer authenticity, secrecy or authorization from successful decoding.

Start with an assertion that fails for the intended reason. A missing tool, permission failure or skipped case cannot serve as that failure. Restore the correct implementation, repeat both checks and keep the failing fixture in the suite.

## Handoff

Report fixture names, equality results and the error category for the swapped packet. Keep storage addresses out of logs.

Record the revision, runtime, command, exit status and skipped services. Separate the observed baseline, the observed application result and what remains unverified. Stop when the version or surface differs from the one reviewed. Request an updated source reference before proceeding.

[Integration](use.md) · [Machine contract](../FJELL_AGENT.json)
