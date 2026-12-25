# Verify fjell-core 0.1.0a1

## Reproduce from source

[Baseline 0.1.0a1 at a52f559c3d45](https://github.com/fjellgrunn/python-core/tree/a52f559c3d45a30109ca53cae544a382e5309e34) · [Evidence file](https://github.com/fjellgrunn/python-core/blob/a52f559c3d45a30109ca53cae544a382e5309e34/tests/test_contract.py)

Run source checks only from a clean, trusted checkout. An installed package may omit the test suite. Read the test file, fixtures, hooks and service requirements before running any commands. Installation may download dependencies and execute project build steps.

Start in a fresh Python 3.11+ virtual environment with Git available. Read skipped-test reasons. A skipped service case gives no backend result.

```sh
python -m pip install -e '.[dev]'
python -m pip check
python -m pytest -q tests/test_contract.py
```

## Test the consumer separately

The following is a proposed application exercise. The linked source check covers one part of the problem. It cannot certify the consuming application.

1. Audit the application boundary where a returned record is paired with the requested key. Specify exactly which comparisons use typed equality.
2. **Observe success.** The exact address of A/0 matches itself after a round trip, and returning B/0 for the same request is detected.
3. **Break one assumption.** Substitute an otherwise identical record with a different parent. Stop before exposing it. A local-ID-only comparison would incorrectly accept it.
4. **Check the boundary.** A normalized wire spelling is a transport decision. Keep it out of persistent indexes unless that equivalence is part of the domain.

Start with an assertion that fails for the intended reason. A missing tool, permission failure or skipped case cannot serve as that failure. Restore the correct implementation, repeat both checks and keep the failing fixture in the suite.

## Handoff

Show the comparator or read contract used, the mismatch observation and what the caller received.

Record the revision, runtime, command, exit status and skipped services. Separate the observed baseline, the observed application result and what remains unverified. Stop when the version or surface differs from the one reviewed. Request an updated source reference before proceeding.

[Integration](use.md) · [Machine contract](../FJELL_AGENT.json)
