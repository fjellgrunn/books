# Using fjell-lib-sql 0.1.0-alpha.1 with an agent

Relational uniqueness must match the Item's identity. Decide whether the adapter maps existing columns or owns a dedicated representation.

**Read first.** Open [FJELL_AGENT.json](FJELL_AGENT.json) beside this file. Check `distribution` against the application before selecting `SqliteStore`, `PostgresStore`. This source preview uses pinned Git revisions. Check the exact commit before relying on an API or feature.

Enable sqlite or postgres explicitly. A SQLite store borrows the connection. A PostgreSQL store accepts a mutable GenericClient, including a transaction. Keep the store within that lifetime and verify after commit or rollback.

**Skip it when appropriate.** A report over an existing view can use a query directly when it does not reconstruct or mutate Items.

**First test.** Insert the same complete identity twice. An explicit duplicate outcome must leave one row and preserve the original body.

Choose the [API references](agent/api.md), [integration guide](agent/use.md), [verification steps](agent/verify.md) or [task instructions](agent/SKILL.md). Use the source instructions only in a matching checkout. This guidance grants no access or permission to change a service.
