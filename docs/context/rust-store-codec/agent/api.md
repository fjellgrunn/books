# Source map · fjell-store-codec 0.1.0

Check `fjell-store-codec` in Cargo.lock. The default crate name in source is `fjell_store_codec`. Check for a local dependency rename in Cargo.toml.

## Start here

- [`StoreCodec`](https://github.com/fjellgrunn/rust-store-codec/blob/76282c99f10e72a7dcf1d3153a267ee9643e9eec/src/lib.rs#L37) · declaration
- [`Packet`](https://github.com/fjellgrunn/rust-store-codec/blob/76282c99f10e72a7dcf1d3153a267ee9643e9eec/src/lib.rs#L27) · declaration
- [`label`](https://github.com/fjellgrunn/rust-store-codec/blob/76282c99f10e72a7dcf1d3153a267ee9643e9eec/src/lib.rs#L15) · declaration

Pack one Item, keep the returned storage identity and pass the expected Key when unpacking a read. Alter that key in a test. Compare the packet bytes with another implementation's fixture.

Use these anchors to inspect the declarations and the relevant examples in a single revision. A file path is a reference for reading source. It does not grant a supported deep import. Confirm argument and return types before editing the caller.

## Read a check before implementing

- [`reference_bytes`](https://github.com/fjellgrunn/rust-store-codec/blob/76282c99f10e72a7dcf1d3153a267ee9643e9eec/tests/codec.rs#L24)
- [`reject_bad_input`](https://github.com/fjellgrunn/rust-store-codec/blob/76282c99f10e72a7dcf1d3153a267ee9643e9eec/tests/codec.rs#L47)
- [`scope_pages_metrics`](https://github.com/fjellgrunn/rust-store-codec/blob/76282c99f10e72a7dcf1d3153a267ee9643e9eec/tests/codec.rs#L88)
- [`closed_imports`](https://github.com/fjellgrunn/rust-store-codec/blob/76282c99f10e72a7dcf1d3153a267ee9643e9eec/tests/codec.rs#L126)

The [reference file](https://github.com/fjellgrunn/rust-store-codec/blob/76282c99f10e72a7dcf1d3153a267ee9643e9eec/tests/codec.rs) comes from `76282c99f10e72a7dcf1d3153a267ee9643e9eec`. Its SHA-256 is `499ec97a01228c95f9cdf6680f3ad80f79e57dbf2ec635be843203a49a970719`. Compare the complete file at that commit with the recorded bytes if there is a version discrepancy.

## Catch the wrong result

Exchange the bodies while keeping both addresses fixed. Fail the read before returning either body to the application.

[Run the source checks](verify.md) · [Plan an integration](use.md)
