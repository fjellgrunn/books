# Using @fjell/lib-fs 5.0.1 with an agent

A file name is a physical representation of an address. The first writer's content and full parent path must survive both restart and retry.

**Read first.** Open [FJELL_AGENT.json](FJELL_AGENT.json) beside this file. Check `distribution` against the application before selecting `createContainedFilesystemLibrary2`. Check the installed version and integrity in the application's lockfile. A repository branch can predate the installed package.

Start with a private temporary directory and read back through the library operations. Test the same local ID under another parent. On a duplicate compare content before deciding whether the earlier attempt succeeded.

**Skip it when appropriate.** A transient computation with no reopen requirement can use the in-memory store.

**First test.** Race two creates for the same address with different amounts. Require a single winner and an unchanged winner on a subsequent duplicate.

Choose the [API references](agent/api.md), [integration guide](agent/use.md), [verification steps](agent/verify.md) or [task instructions](agent/SKILL.md). Use the source instructions only in a matching checkout. This guidance grants no access or permission to change a service.
