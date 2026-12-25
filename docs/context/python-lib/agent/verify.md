# Verify fjell-lib 0.1.0a1

## Reproduce from source

[Baseline 0.1.0a1 at de490f7139c5](https://github.com/fjellgrunn/python-lib/tree/de490f7139c5bb06c2ad94a1c955e20b31ee093d) · [Evidence file](https://github.com/fjellgrunn/python-lib/blob/de490f7139c5bb06c2ad94a1c955e20b31ee093d/tests/test_contract.py)

Run source checks only from a clean, trusted checkout. An installed package may omit the test suite. Read the test file, fixtures, hooks and service requirements before running any commands. Installation may download dependencies and execute project build steps.

Start in a fresh Python 3.11+ virtual environment with Git available. Read skipped-test reasons. A skipped service case gives no backend result.

```sh
python -m pip install -e '.[dev]'
python -m pip check
python -m pytest -q tests/test_contract.py
```

## Test the consumer separately

The following is a proposed application exercise. The linked source check covers one part of the problem. It cannot certify the consuming application.

1. Put a policy on a write. Use one permitted amount change and one request outside the writable scope. Count calls below the policy.
2. **Observe success.** The permitted request reaches storage once and the result has the original full address.
3. **Break one assumption.** Deny an otherwise well-formed request. No write or success notification may escape. Overlap requests for A and B to expose shared context.
4. **Check the boundary.** A post-write failure can occur after persistence. Decide how the caller reconciles that state before attempting another mutation.

Start with an assertion that fails for the intended reason. A missing tool, permission failure or skipped case cannot serve as that failure. Restore the correct implementation, repeat both checks and keep the failing fixture in the suite.

## Handoff

Report ordering, storage-call counts and the authoritative value after each attempt.

Record the revision, runtime, command, exit status and skipped services. Separate the observed baseline, the observed application result and what remains unverified. Stop when the version or surface differs from the one reviewed. Request an updated source reference before proceeding.

[Integration](use.md) · [Machine contract](../FJELL_AGENT.json)
