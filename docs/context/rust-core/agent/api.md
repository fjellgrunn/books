# Source map · fjell-core 0.1.0-alpha.1

Check `fjell-core` in Cargo.lock. The default crate name in source is `fjell_core`. Check for a local dependency rename in Cargo.toml.

## Start here

- [`Reader`](https://github.com/fjellgrunn/rust-core/blob/a602d1ae9855724473ce6608e3fe611f3bc51943/src/lib.rs#L6) · declaration
- [`Collection`](https://github.com/fjellgrunn/rust-core/blob/a602d1ae9855724473ce6608e3fe611f3bc51943/src/lib.rs#L16) · declaration
- [`Store`](https://github.com/fjellgrunn/rust-core/blob/a602d1ae9855724473ce6608e3fe611f3bc51943/src/lib.rs#L27) · declaration
- [`copy_verified`](https://github.com/fjellgrunn/rust-core/blob/a602d1ae9855724473ce6608e3fe611f3bc51943/src/lib.rs#L49) · declaration

Use a Reader bound for a lookup and a Store bound for writes. Match Result and Option separately. For copy_verified, test an identical retry and verify the source again after a conflict.

Use these anchors to inspect the declarations and the relevant examples in a single revision. A file path is a reference for reading source. It does not grant a supported deep import. Confirm argument and return types before editing the caller.

## Read a check before implementing

- [`copy_and_retry`](https://github.com/fjellgrunn/rust-core/blob/a602d1ae9855724473ce6608e3fe611f3bc51943/tests/contract.rs#L29)
- [`missing_or_mismatch`](https://github.com/fjellgrunn/rust-core/blob/a602d1ae9855724473ce6608e3fe611f3bc51943/tests/contract.rs#L47)
- [`source_changes_during_copy`](https://github.com/fjellgrunn/rust-core/blob/a602d1ae9855724473ce6608e3fe611f3bc51943/tests/contract.rs#L58)

The [reference file](https://github.com/fjellgrunn/rust-core/blob/a602d1ae9855724473ce6608e3fe611f3bc51943/tests/contract.rs) comes from `a602d1ae9855724473ce6608e3fe611f3bc51943`. Its SHA-256 is `d8861df7767f69a6f805bafa16cfbda12cb7fea72624562e11c2c494d891f004`. Compare the complete file at that commit with the recorded bytes if there is a version discrepancy.

## Catch the wrong result

Substitute an otherwise identical record with a different parent. Stop before exposing it. A local-ID-only comparison would incorrectly accept it.

[Run the source checks](verify.md) · [Plan an integration](use.md)
