# Using fjell-lib 0.1.0-alpha.1 with an agent

A business rule shared by several adapters belongs at the operation boundary. Make its ordering and failure behavior observable.

**Read first.** Open [FJELL_AGENT.json](FJELL_AGENT.json) beside this file. Check `distribution` against the application before selecting `MemoryStore`, `Library`. This source preview uses pinned Git revisions. Check the exact commit before relying on an API or feature.

Start with MemoryStore and import the needed reader and store traits from the same revision of fjell-core. Wrap it in a Library for policy and compare the underlying record after a rejected write.

**Skip it when appropriate.** A pure projection over an already authorized record can stay a function.

**First test.** Deny an otherwise well-formed request. No write or success notification may escape. Overlap requests for A and B to expose shared context.

Choose the [API references](agent/api.md), [integration guide](agent/use.md), [verification steps](agent/verify.md) or [task instructions](agent/SKILL.md). Use the source instructions only in a matching checkout. This guidance grants no access or permission to change a service.
