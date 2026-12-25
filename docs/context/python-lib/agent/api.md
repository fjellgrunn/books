# Source map · fjell-lib 0.1.0a1

Inspect `fjell_lib`. Confirm the distribution and the loaded module belong to the same virtual environment.

## Start here

- [`MemoryStore`](https://github.com/fjellgrunn/python-lib/blob/de490f7139c5bb06c2ad94a1c955e20b31ee093d/src/fjell_lib/__init__.py#L13) · declaration
- [`Library`](https://github.com/fjellgrunn/python-lib/blob/de490f7139c5bb06c2ad94a1c955e20b31ee093d/src/fjell_lib/__init__.py#L54) · declaration

Seed an in-memory store with two owners and put a policy on the Library. Inspect child pages and test an attempted mutation outside the policy. Cover the direct store and the policy boundary separately.

Use these anchors to inspect the declarations and the relevant examples in a single revision. A file path is a reference for reading source. It does not grant a supported deep import. Confirm argument and return types before editing the caller.

## Read a check before implementing

- [`test_lifecycle`](https://github.com/fjellgrunn/python-lib/blob/de490f7139c5bb06c2ad94a1c955e20b31ee093d/tests/test_contract.py#L14)
- [`test_policy`](https://github.com/fjellgrunn/python-lib/blob/de490f7139c5bb06c2ad94a1c955e20b31ee093d/tests/test_contract.py#L33)
- [`test_collection`](https://github.com/fjellgrunn/python-lib/blob/de490f7139c5bb06c2ad94a1c955e20b31ee093d/tests/test_contract.py#L54)
- [`test_concurrent_replace`](https://github.com/fjellgrunn/python-lib/blob/de490f7139c5bb06c2ad94a1c955e20b31ee093d/tests/test_contract.py#L63)

The [reference file](https://github.com/fjellgrunn/python-lib/blob/de490f7139c5bb06c2ad94a1c955e20b31ee093d/tests/test_contract.py) comes from `de490f7139c5bb06c2ad94a1c955e20b31ee093d`. Its SHA-256 is `257ee5db491512ae0e70bf01c73d06baffca7263bb898f63e2e21c2ed9e90923`. Compare the complete file at that commit with the recorded bytes if there is a version discrepancy.

## Catch the wrong result

Deny an otherwise well-formed request. No write or success notification may escape. Overlap requests for A and B to expose shared context.

[Run the source checks](verify.md) · [Plan an integration](use.md)
