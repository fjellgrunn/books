# Domain library in Rust · fjell-lib 0.1.0-alpha.1

A business rule shared by several adapters belongs at the operation boundary. Make its ordering and failure behavior observable.

## Check the fit

A pure projection over an already authorized record can stay a function.

A post-write failure can occur after persistence. Decide how the caller reconciles that state before attempting another mutation.

## Locate the implementation

Use Cargo.lock and cargo metadata to locate the selected crate source. Check the Git revision and active features, including transitive features. The expected entry in the distributed project is `AGENTS.md`. If an older artifact has no guide, compare the version and revision with the [reference checkout](https://github.com/fjellgrunn/rust-lib/tree/a312afbd9ae31ae1521e5e6417519af0c1c408ea). Use the matching guide as an external reference.

This source preview uses pinned Git revisions. Check the exact commit before relying on an API or feature.

## Start with the public surface

`MemoryStore`, `Library`

Start with MemoryStore and import the needed reader and store traits from the same revision of fjell-core. Wrap it in a Library for policy and compare the underlying record after a rejected write.

Find the relevant definitions in [the source map](api.md). Inspect [the source example or test](https://github.com/fjellgrunn/rust-lib/blob/a312afbd9ae31ae1521e5e6417519af0c1c408ea/tests/contract.rs) for concrete argument shapes. Confirm imports with the package's own exports. Avoid paths inside an implementation just because an example can reach them from its source checkout.

## Ask for a bounded change

Put a policy on a write. Use one permitted amount change and one request outside the writable scope. Count calls below the policy.

Keep application policy separate from what a library demonstrates. The permitted request reaches storage once and the result has the original full address. Confirm the counterexample in [the verification guide](verify.md) before enabling the change.

## Give the agent a starting point

In a project-aware coding tool such as Claude Code, point to the exact installed directory. In ChatGPT, share the contract file, public declarations or cited test, and a small synthetic input. Omit customer data and credentials. Without a runner, ask for a test and label its result as predicted.

> Read the installed fjell-lib manifest and FJELL_AGENT.json or the attached copies. State the revision and one reason to skip this dependency. Put a policy on a write. Use one permitted amount change and one request outside the writable scope. Count calls below the policy. First propose a failing check. Deny an otherwise well-formed request. No write or success notification may escape. Overlap requests for A and B to expose shared context. Use only synthetic data. Ask before any external write or new service. Separate predictions from tests you actually ran. Report ordering, storage-call counts and the authoritative value after each attempt.

[Read the machine contract](../FJELL_AGENT.json) · [Open the workflow](SKILL.md)
