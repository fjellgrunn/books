# Source map · fjell-types 0.1.0-alpha.1

Check `fjell-types` in Cargo.lock. The default crate name in source is `fjell_types`. Check for a local dependency rename in Cargo.toml.

## Start here

- [`Key`](https://github.com/fjellgrunn/rust-types/blob/30fabcb2547019050ce87bb88fb2a0e5c5b86843/src/lib.rs#L73) · declaration
- [`Id`](https://github.com/fjellgrunn/rust-types/blob/30fabcb2547019050ce87bb88fb2a0e5c5b86843/src/lib.rs#L34) · declaration
- [`Location`](https://github.com/fjellgrunn/rust-types/blob/30fabcb2547019050ce87bb88fb2a0e5c5b86843/src/lib.rs#L67) · declaration
- [`Item`](https://github.com/fjellgrunn/rust-types/blob/30fabcb2547019050ce87bb88fb2a0e5c5b86843/src/lib.rs#L188) · declaration
- [`loads`](https://github.com/fjellgrunn/rust-types/blob/30fabcb2547019050ce87bb88fb2a0e5c5b86843/src/lib.rs#L361) · declaration
- [`dumps`](https://github.com/fjellgrunn/rust-types/blob/30fabcb2547019050ce87bb88fb2a0e5c5b86843/src/lib.rs#L372) · declaration

Use Key::new and child to derive the nested key. Match the ID variant before converting to wire text. Include numeric zero and a string that looks like a number in the test corpus.

Use these anchors to inspect the declarations and the relevant examples in a single revision. A file path is a reference for reading source. It does not grant a supported deep import. Confirm argument and return types before editing the caller.

## Read a check before implementing

- [`key_corpus`](https://github.com/fjellgrunn/rust-types/blob/30fabcb2547019050ce87bb88fb2a0e5c5b86843/tests/contract.rs#L8)
- [`document_contract`](https://github.com/fjellgrunn/rust-types/blob/30fabcb2547019050ce87bb88fb2a0e5c5b86843/tests/contract.rs#L31)
- [`numeric_snapshot_equality_is_recursive_and_type_safe`](https://github.com/fjellgrunn/rust-types/blob/30fabcb2547019050ce87bb88fb2a0e5c5b86843/tests/contract.rs#L66)
- [`managed_event_profile_uses_real_calendar_dates_and_exact_milliseconds`](https://github.com/fjellgrunn/rust-types/blob/30fabcb2547019050ce87bb88fb2a0e5c5b86843/tests/contract.rs#L92)

The [reference file](https://github.com/fjellgrunn/rust-types/blob/30fabcb2547019050ce87bb88fb2a0e5c5b86843/tests/contract.rs) comes from `30fabcb2547019050ce87bb88fb2a0e5c5b86843`. Its SHA-256 is `28357867cecaae3d4ceba9d9d110885ff301e89e7fcfca855ffe6711dc7bb227`. Compare the complete file at that commit with the recorded bytes if there is a version discrepancy.

## Catch the wrong result

Feed the text "0" to a numeric contract. Reject it or keep it distinct under an explicitly mixed contract. A truthiness check that drops 0 fails.

[Run the source checks](verify.md) · [Plan an integration](use.md)
