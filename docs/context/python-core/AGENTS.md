# Using fjell-core 0.1.0a1 with an agent

Several implementations need the same answer to the question of which Item was requested. Agree on identity before moving values.

**Read first.** Open [FJELL_AGENT.json](FJELL_AGENT.json) beside this file. Check `distribution` against the application before selecting `Reader`, `Store`, `Collection`, `copy_verified`, `Conflict`. This source preview uses pinned Git revisions. Check the exact commit before relying on an API or feature.

Keep the dependency typed as a reader until a mutation is necessary. Exercise copy_verified with an absent destination, an identical retry and divergent content. The source remains authoritative after a failed comparison.

**Skip it when appropriate.** A single store with no conversion step already has a tested primary-key comparison.

**First test.** Substitute an otherwise identical record with a different parent. Stop before exposing it. A local-ID-only comparison would incorrectly accept it.

Choose the [API references](agent/api.md), [integration guide](agent/use.md), [verification steps](agent/verify.md) or [task instructions](agent/SKILL.md). Use the source instructions only in a matching checkout. This guidance grants no access or permission to change a service.
