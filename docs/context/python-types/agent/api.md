# Source map · fjell-types 0.1.0a1

Inspect `fjell_types`. Confirm the distribution and the loaded module belong to the same virtual environment.

## Start here

- [`Key`](https://github.com/fjellgrunn/python-types/blob/deb16285d7f57ea5e4dc99bd98cae6e60ede4511/src/fjell_types/__init__.py#L116) · declaration
- [`Location`](https://github.com/fjellgrunn/python-types/blob/deb16285d7f57ea5e4dc99bd98cae6e60ede4511/src/fjell_types/__init__.py#L103) · declaration
- [`Item`](https://github.com/fjellgrunn/python-types/blob/deb16285d7f57ea5e4dc99bd98cae6e60ede4511/src/fjell_types/__init__.py#L223) · declaration
- [`loads`](https://github.com/fjellgrunn/python-types/blob/deb16285d7f57ea5e4dc99bd98cae6e60ede4511/src/fjell_types/__init__.py#L267) · declaration
- [`dumps`](https://github.com/fjellgrunn/python-types/blob/deb16285d7f57ea5e4dc99bd98cae6e60ede4511/src/fjell_types/__init__.py#L275) · declaration

Construct the parent Key, then derive the entry with child. Inspect the serialized key and compare the typed values after decoding. Include a boolean as a failing numeric ID case because Python treats bool as a subclass of int.

Use these anchors to inspect the declarations and the relevant examples in a single revision. A file path is a reference for reading source. It does not grant a supported deep import. Confirm argument and return types before editing the caller.

## Read a check before implementing

- [`test_portable_keys`](https://github.com/fjellgrunn/python-types/blob/deb16285d7f57ea5e4dc99bd98cae6e60ede4511/tests/test_contract.py#L14)
- [`test_invalid_keys`](https://github.com/fjellgrunn/python-types/blob/deb16285d7f57ea5e4dc99bd98cae6e60ede4511/tests/test_contract.py#L25)
- [`test_child_depth_and_types`](https://github.com/fjellgrunn/python-types/blob/deb16285d7f57ea5e4dc99bd98cae6e60ede4511/tests/test_contract.py#L30)
- [`test_envelope_immutable`](https://github.com/fjellgrunn/python-types/blob/deb16285d7f57ea5e4dc99bd98cae6e60ede4511/tests/test_contract.py#L43)
- [`test_bad_snapshot`](https://github.com/fjellgrunn/python-types/blob/deb16285d7f57ea5e4dc99bd98cae6e60ede4511/tests/test_contract.py#L65)
- [`test_invalid_data`](https://github.com/fjellgrunn/python-types/blob/deb16285d7f57ea5e4dc99bd98cae6e60ede4511/tests/test_contract.py#L83)

The [reference file](https://github.com/fjellgrunn/python-types/blob/deb16285d7f57ea5e4dc99bd98cae6e60ede4511/tests/test_contract.py) comes from `deb16285d7f57ea5e4dc99bd98cae6e60ede4511`. Its SHA-256 is `f7313ad0d821d39a78d42b96cf68c913eff5c3c823094f59f87403af1fbab68e`. Compare the complete file at that commit with the recorded bytes if there is a version discrepancy.

## Catch the wrong result

Feed the text "0" to a numeric contract. Reject it or keep it distinct under an explicitly mixed contract. A truthiness check that drops 0 fails.

[Run the source checks](verify.md) · [Plan an integration](use.md)
