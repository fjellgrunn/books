# Source map · @fjell/store-codec 0.1.0

Resolve `@fjell/store-codec` in the consuming workspace. Check the exact export map, declarations and ESM entry point before generating an import.

## Start here

- [`StoreCodec`](https://github.com/fjellgrunn/store-codec/blob/f4b1dc0dd37ba43a83d54050ba8f23cd6aeb9168/src/index.ts#L86) · declaration
- [`Packet`](https://github.com/fjellgrunn/store-codec/blob/f4b1dc0dd37ba43a83d54050ba8f23cd6aeb9168/src/index.ts#L52) · declaration
- [`label`](https://github.com/fjellgrunn/store-codec/blob/f4b1dc0dd37ba43a83d54050ba8f23cd6aeb9168/src/index.ts#L66) · declaration

Use the same domain and storage scope on pack and unpack. Treat packet identity and body as a pair. Verify against the requested address before making a decoded value visible.

Use these anchors to inspect the declarations and the relevant examples in a single revision. A file path is a reference for reading source. It does not grant a supported deep import. Confirm argument and return types before editing the caller.

## Read a check before implementing

- [`wire format is stable for both included domains, including escaped ids and a deleted record`](https://github.com/fjellgrunn/store-codec/blob/f4b1dc0dd37ba43a83d54050ba8f23cd6aeb9168/tests/codec.test.mjs#L22)
- [`a parser accepting input does not suffice to load it`](https://github.com/fjellgrunn/store-codec/blob/f4b1dc0dd37ba43a83d54050ba8f23cd6aeb9168/tests/codec.test.mjs#L40)
- [`neither the domain nor a mutable input escapes as authoritative state`](https://github.com/fjellgrunn/store-codec/blob/f4b1dc0dd37ba43a83d54050ba8f23cd6aeb9168/tests/codec.test.mjs#L65)
- [`distinct checked labels, group coordinates and bounded pages`](https://github.com/fjellgrunn/store-codec/blob/f4b1dc0dd37ba43a83d54050ba8f23cd6aeb9168/tests/codec.test.mjs#L77)
- [`the complete import checks parents and references, a single row checks only shape`](https://github.com/fjellgrunn/store-codec/blob/f4b1dc0dd37ba43a83d54050ba8f23cd6aeb9168/tests/codec.test.mjs#L122)

The [reference file](https://github.com/fjellgrunn/store-codec/blob/f4b1dc0dd37ba43a83d54050ba8f23cd6aeb9168/tests/codec.test.mjs) comes from `f4b1dc0dd37ba43a83d54050ba8f23cd6aeb9168`. Its SHA-256 is `d88e92b70bb186441a70466f0ed107e4faaa68aed1a188b52cb5935d34b8f069`. Compare the complete file at that commit with the recorded bytes if there is a version discrepancy.

## Catch the wrong result

Exchange the bodies while keeping both addresses fixed. Fail the read before returning either body to the application.

[Run the source checks](verify.md) · [Plan an integration](use.md)
