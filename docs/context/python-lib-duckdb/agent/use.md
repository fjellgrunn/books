# DuckDB in Python · fjell-lib-duckdb 0.1.0

A closed reporting edition answers a fixed question without reading a mutable live system during the query.

## Check the fit

Use a point reader for the latest balance. A historical edition has deliberately different freshness semantics.

Supply a consistent authorized input snapshot. A query engine cannot reconstruct the authorization or observation boundary that produced it.

## Locate the implementation

In a wheel use the package's guides directory. In a source checkout start at the repository root. Verify the distribution with importlib.metadata before importing application code. The expected entry in the distributed project is `fjell_lib_duckdb/guides/AGENTS.md`. If an older artifact has no guide, compare the version and revision with the [reference checkout](https://github.com/fjellgrunn/python-lib-duckdb/tree/d02c242f22c511d2dadc030a72c12581f633135a). Use the matching guide as an external reference.

Use a checked source revision and its lockfile. A version label alone does not establish registry availability.

## Start with the public surface

`DuckArchive`, `Edition`, `MissingEdition`

Open a temporary database, initialize once and capture a closed edition. Verify a scoped sum in integer minor units, reopen and select by the same edition label.

Find the relevant definitions in [the source map](api.md). Inspect [the source example or test](https://github.com/fjellgrunn/python-lib-duckdb/blob/d02c242f22c511d2dadc030a72c12581f633135a/tests/test_archive.py) for concrete argument shapes. Confirm imports with the package's own exports. Avoid paths inside an implementation just because an example can reach them from its source checkout.

## Ask for a bounded change

Capture two named editions that differ by one amount. Reopen the database, query the earlier edition again and compare grouped totals.

Keep application policy separate from what a library demonstrates. The first total stays fixed. The second reflects the change. Only child entries of the chosen kind, account and currency contribute. Confirm the counterexample in [the verification guide](verify.md) before enabling the change.

## Give the agent a starting point

In a project-aware coding tool such as Claude Code, point to the exact installed directory. In ChatGPT, share the contract file, public declarations or cited test, and a small synthetic input. Omit customer data and credentials. Without a runner, ask for a test and label its result as predicted.

> Read the installed fjell-lib-duckdb manifest and FJELL_AGENT.json or the attached copies. State the revision and one reason to skip this dependency. Capture two named editions that differ by one amount. Reopen the database, query the earlier edition again and compare grouped totals. First propose a failing check. Ask for a nonexistent edition and for an existing empty edition. Distinguish absence from an empty answer. Refuse to overwrite a closed edition. Use only synthetic data. Ask before any external write or new service. Separate predictions from tests you actually ran. Report edition labels, included record counts, currency and the amounts on both sides of reopen.

[Read the machine contract](../FJELL_AGENT.json) · [Open the workflow](SKILL.md)
