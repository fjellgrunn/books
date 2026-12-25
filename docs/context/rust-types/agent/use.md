# Item identity in Rust · fjell-types 0.1.0-alpha.1

A local number can identify several records. Make the full address part of the type before a record crosses an interface.

## Check the fit

An internal list of globally unique scalar identifiers has no owner to reconstruct.

An address identifies a record. Permission to read it comes from the caller's authenticated scope.

## Locate the implementation

Use Cargo.lock and cargo metadata to locate the selected crate source. Check the Git revision and active features, including transitive features. The expected entry in the distributed project is `AGENTS.md`. If an older artifact has no guide, compare the version and revision with the [reference checkout](https://github.com/fjellgrunn/rust-types/tree/30fabcb2547019050ce87bb88fb2a0e5c5b86843). Use the matching guide as an external reference.

This source preview uses pinned Git revisions. Check the exact commit before relying on an API or feature.

## Start with the public surface

`Key`, `Id`, `Location`, `Item`, `loads`, `dumps`

Use Key::new and child to derive the nested key. Match the ID variant before converting to wire text. Include numeric zero and a string that looks like a number in the test corpus.

Find the relevant definitions in [the source map](api.md). Inspect [the source example or test](https://github.com/fjellgrunn/rust-types/blob/30fabcb2547019050ce87bb88fb2a0e5c5b86843/tests/contract.rs) for concrete argument shapes. Confirm imports with the package's own exports. Avoid paths inside an implementation just because an example can reach them from its source checkout.

## Ask for a bounded change

Give an account an independent key and its entries contained keys. Round-trip one entry through the application's existing JSON boundary.

Keep application policy separate from what a library demonstrates. Entry 0 under A and entry 0 under B occupy different slots. The number 0 is still a number after decoding. Confirm the counterexample in [the verification guide](verify.md) before enabling the change.

## Give the agent a starting point

In a project-aware coding tool such as Claude Code, point to the exact installed directory. In ChatGPT, share the contract file, public declarations or cited test, and a small synthetic input. Omit customer data and credentials. Without a runner, ask for a test and label its result as predicted.

> Read the installed fjell-types manifest and FJELL_AGENT.json or the attached copies. State the revision and one reason to skip this dependency. Give an account an independent key and its entries contained keys. Round-trip one entry through the application's existing JSON boundary. First propose a failing check. Feed the text "0" to a numeric contract. Reject it or keep it distinct under an explicitly mixed contract. A truthiness check that drops 0 fails. Use only synthetic data. Ask before any external write or new service. Separate predictions from tests you actually ran. Show both serialized keys and a test that would collide if indexed by local ID alone.

[Read the machine contract](../FJELL_AGENT.json) · [Open the workflow](SKILL.md)
