# Source map · fjell-lib 0.1.0-alpha.1

Check `fjell-lib` in Cargo.lock. The default crate name in source is `fjell_lib`. Check for a local dependency rename in Cargo.toml.

## Start here

- [`MemoryStore`](https://github.com/fjellgrunn/rust-lib/blob/a312afbd9ae31ae1521e5e6417519af0c1c408ea/src/lib.rs#L9) · declaration
- [`Library`](https://github.com/fjellgrunn/rust-lib/blob/a312afbd9ae31ae1521e5e6417519af0c1c408ea/src/lib.rs#L74) · declaration

Start with MemoryStore and import the needed reader and store traits from the same revision of fjell-core. Wrap it in a Library for policy and compare the underlying record after a rejected write.

Use these anchors to inspect the declarations and the relevant examples in a single revision. A file path is a reference for reading source. It does not grant a supported deep import. Confirm argument and return types before editing the caller.

## Read a check before implementing

- [`lifecycle_and_listing`](https://github.com/fjellgrunn/rust-lib/blob/a312afbd9ae31ae1521e5e6417519af0c1c408ea/tests/contract.rs#L56)
- [`policy_rejections_and_permitted_change`](https://github.com/fjellgrunn/rust-lib/blob/a312afbd9ae31ae1521e5e6417519af0c1c408ea/tests/contract.rs#L62)

The [reference file](https://github.com/fjellgrunn/rust-lib/blob/a312afbd9ae31ae1521e5e6417519af0c1c408ea/tests/contract.rs) comes from `a312afbd9ae31ae1521e5e6417519af0c1c408ea`. Its SHA-256 is `9943812be335cf201814a5b5d36f2aac6d75f2f0beb4862a395e5ce1211620d8`. Compare the complete file at that commit with the recorded bytes if there is a version discrepancy.

## Catch the wrong result

Deny an otherwise well-formed request. No write or success notification may escape. Overlap requests for A and B to expose shared context.

[Run the source checks](verify.md) · [Plan an integration](use.md)
