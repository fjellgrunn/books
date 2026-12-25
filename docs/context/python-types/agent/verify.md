# Verify fjell-types 0.1.0a1

## Reproduce from source

[Baseline 0.1.0a1 at deb16285d7f5](https://github.com/fjellgrunn/python-types/tree/deb16285d7f57ea5e4dc99bd98cae6e60ede4511) · [Evidence file](https://github.com/fjellgrunn/python-types/blob/deb16285d7f57ea5e4dc99bd98cae6e60ede4511/tests/test_contract.py)

Run source checks only from a clean, trusted checkout. An installed package may omit the test suite. Read the test file, fixtures, hooks and service requirements before running any commands. Installation may download dependencies and execute project build steps.

Start in a fresh Python 3.11+ virtual environment with Git available. Read skipped-test reasons. A skipped service case gives no backend result.

```sh
python -m pip install -e '.[dev]'
python -m pip check
python -m pytest -q tests/test_contract.py
```

## Test the consumer separately

The following is a proposed application exercise. The linked source check covers one part of the problem. It cannot certify the consuming application.

1. Give an account an independent key and its entries contained keys. Round-trip one entry through the application's existing JSON boundary.
2. **Observe success.** Entry 0 under A and entry 0 under B occupy different slots. The number 0 is still a number after decoding.
3. **Break one assumption.** Feed the text "0" to a numeric contract. Reject it or keep it distinct under an explicitly mixed contract. A truthiness check that drops 0 fails.
4. **Check the boundary.** An address identifies a record. Permission to read it comes from the caller's authenticated scope.

Start with an assertion that fails for the intended reason. A missing tool, permission failure or skipped case cannot serve as that failure. Restore the correct implementation, repeat both checks and keep the failing fixture in the suite.

## Handoff

Show both serialized keys and a test that would collide if indexed by local ID alone.

Record the revision, runtime, command, exit status and skipped services. Separate the observed baseline, the observed application result and what remains unverified. Stop when the version or surface differs from the one reviewed. Request an updated source reference before proceeding.

[Integration](use.md) · [Machine contract](../FJELL_AGENT.json)
