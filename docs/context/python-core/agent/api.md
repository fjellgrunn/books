# Source map · fjell-core 0.1.0a1

Inspect `fjell_core`. Confirm the distribution and the loaded module belong to the same virtual environment.

## Start here

- [`Reader`](https://github.com/fjellgrunn/python-core/blob/a52f559c3d45a30109ca53cae544a382e5309e34/src/fjell_core/__init__.py#L18) · declaration
- [`Store`](https://github.com/fjellgrunn/python-core/blob/a52f559c3d45a30109ca53cae544a382e5309e34/src/fjell_core/__init__.py#L22) · declaration
- [`Collection`](https://github.com/fjellgrunn/python-core/blob/a52f559c3d45a30109ca53cae544a382e5309e34/src/fjell_core/__init__.py#L28) · declaration
- [`copy_verified`](https://github.com/fjellgrunn/python-core/blob/a52f559c3d45a30109ca53cae544a382e5309e34/src/fjell_core/__init__.py#L34) · declaration
- [`Conflict`](https://github.com/fjellgrunn/python-core/blob/a52f559c3d45a30109ca53cae544a382e5309e34/src/fjell_core/__init__.py#L14) · declaration

Keep the dependency typed as a reader until a mutation is necessary. Exercise copy_verified with an absent destination, an identical retry and divergent content. The source remains authoritative after a failed comparison.

Use these anchors to inspect the declarations and the relevant examples in a single revision. A file path is a reference for reading source. It does not grant a supported deep import. Confirm argument and return types before editing the caller.

## Read a check before implementing

- [`test_copy_retry_and_divergence`](https://github.com/fjellgrunn/python-core/blob/a52f559c3d45a30109ca53cae544a382e5309e34/tests/test_contract.py#L25)
- [`test_wrong_source`](https://github.com/fjellgrunn/python-core/blob/a52f559c3d45a30109ca53cae544a382e5309e34/tests/test_contract.py#L38)
- [`test_mutation_during_copy_and_unknown_write`](https://github.com/fjellgrunn/python-core/blob/a52f559c3d45a30109ca53cae544a382e5309e34/tests/test_contract.py#L45)

The [reference file](https://github.com/fjellgrunn/python-core/blob/a52f559c3d45a30109ca53cae544a382e5309e34/tests/test_contract.py) comes from `a52f559c3d45a30109ca53cae544a382e5309e34`. Its SHA-256 is `0cddf48d61a2a671d65692cc334856ebc5bb0ea099bfeab476d716a59402bb44`. Compare the complete file at that commit with the recorded bytes if there is a version discrepancy.

## Catch the wrong result

Substitute an otherwise identical record with a different parent. Stop before exposing it. A local-ID-only comparison would incorrectly accept it.

[Run the source checks](verify.md) · [Plan an integration](use.md)
