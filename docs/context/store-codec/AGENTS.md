# Using @fjell/store-codec 0.1.0 with an agent

A storage address and the key inside the content can disagree. Validate them together when crossing a storage boundary.

**Read first.** Open [FJELL_AGENT.json](FJELL_AGENT.json) beside this file. Check `distribution` against the application before selecting `StoreCodec`, `Packet`, `label`. Use a checked source revision and its lockfile. A version label alone does not establish registry availability.

Use the same domain and storage scope on pack and unpack. Treat packet identity and body as a pair. Verify against the requested address before making a decoded value visible.

**Skip it when appropriate.** A local object that never becomes a storage address needs no packet encoding.

**First test.** Exchange the bodies while keeping both addresses fixed. Fail the read before returning either body to the application.

Choose the [API references](agent/api.md), [integration guide](agent/use.md), [verification steps](agent/verify.md) or [task instructions](agent/SKILL.md). Use the source instructions only in a matching checkout. This guidance grants no access or permission to change a service.
