# Storage format in TypeScript · @fjell/store-codec 0.1.0

A storage address and the key inside the content can disagree. Validate them together when crossing a storage boundary.

## Check the fit

A local object that never becomes a storage address needs no packet encoding.

Encoding is reversible. Treat addresses as sensitive and do not infer authenticity, secrecy or authorization from successful decoding.

## Locate the implementation

Start at the root of the checked-out project. Match its revision to the consuming lockfile or the example's edition. The expected entry in the distributed project is `AGENTS.md`. If an older artifact has no guide, compare the version and revision with the [reference checkout](https://github.com/fjellgrunn/store-codec/tree/f4b1dc0dd37ba43a83d54050ba8f23cd6aeb9168). Use the matching guide as an external reference.

Use a checked source revision and its lockfile. A version label alone does not establish registry availability.

## Start with the public surface

`StoreCodec`, `Packet`, `label`

Use the same domain and storage scope on pack and unpack. Treat packet identity and body as a pair. Verify against the requested address before making a decoded value visible.

Find the relevant definitions in [the source map](api.md). Inspect [the source example or test](https://github.com/fjellgrunn/store-codec/blob/f4b1dc0dd37ba43a83d54050ba8f23cd6aeb9168/tests/codec.test.mjs) for concrete argument shapes. Confirm imports with the package's own exports. Avoid paths inside an implementation just because an example can reach them from its source checkout.

## Ask for a bounded change

Encode the same entry number in two scopes. Decode each packet with its expected address, then compare complete Items and reference order.

Keep application policy separate from what a library demonstrates. The encoded identities differ between scopes and each verified packet reconstructs exactly one original. Confirm the counterexample in [the verification guide](verify.md) before enabling the change.

## Give the agent a starting point

In a project-aware coding tool such as Claude Code, point to the exact installed directory. In ChatGPT, share the contract file, public declarations or cited test, and a small synthetic input. Omit customer data and credentials. Without a runner, ask for a test and label its result as predicted.

> Read the installed @fjell/store-codec manifest and FJELL_AGENT.json or the attached copies. State the revision and one reason to skip this dependency. Encode the same entry number in two scopes. Decode each packet with its expected address, then compare complete Items and reference order. First propose a failing check. Exchange the bodies while keeping both addresses fixed. Fail the read before returning either body to the application. Use only synthetic data. Ask before any external write or new service. Separate predictions from tests you actually ran. Report fixture names, equality results and the error category for the swapped packet. Keep storage addresses out of logs.

[Read the machine contract](../FJELL_AGENT.json) · [Open the workflow](SKILL.md)
