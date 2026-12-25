# Using fjell-lib-duckdb 0.1.0 with an agent

A closed reporting edition answers a fixed question without reading a mutable live system during the query.

**Read first.** Open [FJELL_AGENT.json](FJELL_AGENT.json) beside this file. Check `distribution` against the application before selecting `DuckArchive`, `Edition`, `MissingEdition`. Use a checked source revision and its lockfile. A version label alone does not establish registry availability.

Open a temporary database, initialize once and capture a closed edition. Verify a scoped sum in integer minor units, reopen and select by the same edition label.

**Skip it when appropriate.** Use a point reader for the latest balance. A historical edition has deliberately different freshness semantics.

**First test.** Ask for a nonexistent edition and for an existing empty edition. Distinguish absence from an empty answer. Refuse to overwrite a closed edition.

Choose the [API references](agent/api.md), [integration guide](agent/use.md), [verification steps](agent/verify.md) or [task instructions](agent/SKILL.md). Use the source instructions only in a matching checkout. This guidance grants no access or permission to change a service.
