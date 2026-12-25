# Source map · fjell-lib-duckdb 0.1.0

Inspect `fjell_lib_duckdb`. Confirm the distribution and the loaded module belong to the same virtual environment.

## Start here

- [`DuckArchive`](https://github.com/fjellgrunn/python-lib-duckdb/blob/d02c242f22c511d2dadc030a72c12581f633135a/src/fjell_lib_duckdb/__init__.py#L25) · declaration
- [`Edition`](https://github.com/fjellgrunn/python-lib-duckdb/blob/d02c242f22c511d2dadc030a72c12581f633135a/src/fjell_lib_duckdb/__init__.py#L63) · declaration
- [`MissingEdition`](https://github.com/fjellgrunn/python-lib-duckdb/blob/d02c242f22c511d2dadc030a72c12581f633135a/src/fjell_lib_duckdb/__init__.py#L21) · declaration

Open a temporary database, initialize once and capture a closed edition. Verify a scoped sum in integer minor units, reopen and select by the same edition label.

Use these anchors to inspect the declarations and the relevant examples in a single revision. A file path is a reference for reading source. It does not grant a supported deep import. Confirm argument and return types before editing the caller.

## Read a check before implementing

- [`test_capture_and_reopen`](https://github.com/fjellgrunn/python-lib-duckdb/blob/d02c242f22c511d2dadc030a72c12581f633135a/tests/test_archive.py#L33)
- [`test_closed_snapshots_and_empty_labels`](https://github.com/fjellgrunn/python-lib-duckdb/blob/d02c242f22c511d2dadc030a72c12581f633135a/tests/test_archive.py#L69)
- [`test_interrupted_capture_rolls_back_both_tables`](https://github.com/fjellgrunn/python-lib-duckdb/blob/d02c242f22c511d2dadc030a72c12581f633135a/tests/test_archive.py#L84)
- [`test_no_lossy_or_mixed_totals`](https://github.com/fjellgrunn/python-lib-duckdb/blob/d02c242f22c511d2dadc030a72c12581f633135a/tests/test_archive.py#L100)
- [`test_damage_is_visible`](https://github.com/fjellgrunn/python-lib-duckdb/blob/d02c242f22c511d2dadc030a72c12581f633135a/tests/test_archive.py#L111)
- [`test_one_racing_capture_wins`](https://github.com/fjellgrunn/python-lib-duckdb/blob/d02c242f22c511d2dadc030a72c12581f633135a/tests/test_archive.py#L127)

The [reference file](https://github.com/fjellgrunn/python-lib-duckdb/blob/d02c242f22c511d2dadc030a72c12581f633135a/tests/test_archive.py) comes from `d02c242f22c511d2dadc030a72c12581f633135a`. Its SHA-256 is `37f4f00529f882a03a063a45b3f64250e269d1944e53c358c620c5595173eed5`. Compare the complete file at that commit with the recorded bytes if there is a version discrepancy.

## Catch the wrong result

Ask for a nonexistent edition and for an existing empty edition. Distinguish absence from an empty answer. Refuse to overwrite a closed edition.

[Run the source checks](verify.md) · [Plan an integration](use.md)
