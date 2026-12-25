# Source map · @fjell/validation 5.0.2

Resolve `@fjell/validation` in the consuming workspace. Check the exact export map, declarations and ESM entry point before generating an import.

## Start here

- [`validateComKey`](https://github.com/fjellgrunn/validation/blob/a6d3e15d36719fb4db6f99672be3842fd85e641e/src/KeyValidator.ts#L307) · declaration

Check the composite key against a coordinate built for the expected relationship. Keep the expected coordinate on the service. Deriving it from the input would allow a malformed path to validate itself.

Use these anchors to inspect the declarations and the relevant examples in a single revision. A file path is a reference for reading source. It does not grant a supported deep import. Confirm argument and return types before editing the caller.

## Read a check before implementing

- [`KeyValidator`](https://github.com/fjellgrunn/validation/blob/a6d3e15d36719fb4db6f99672be3842fd85e641e/tests/KeyValidator.test.ts#L12)
- [`validateKey`](https://github.com/fjellgrunn/validation/blob/a6d3e15d36719fb4db6f99672be3842fd85e641e/tests/KeyValidator.test.ts#L13)
- [`primary library (kta.length === 1)`](https://github.com/fjellgrunn/validation/blob/a6d3e15d36719fb4db6f99672be3842fd85e641e/tests/KeyValidator.test.ts#L14)
- [`should accept valid PriKey`](https://github.com/fjellgrunn/validation/blob/a6d3e15d36719fb4db6f99672be3842fd85e641e/tests/KeyValidator.test.ts#L15)
- [`should accept PriKey with UUID`](https://github.com/fjellgrunn/validation/blob/a6d3e15d36719fb4db6f99672be3842fd85e641e/tests/KeyValidator.test.ts#L22)
- [`should accept PriKey with number pk`](https://github.com/fjellgrunn/validation/blob/a6d3e15d36719fb4db6f99672be3842fd85e641e/tests/KeyValidator.test.ts#L32)

The [reference file](https://github.com/fjellgrunn/validation/blob/a6d3e15d36719fb4db6f99672be3842fd85e641e/tests/KeyValidator.test.ts) comes from `a6d3e15d36719fb4db6f99672be3842fd85e641e`. Its SHA-256 is `de938c8e5860a8e6258484fa4a1334a5357616a09925de58a8e147df06f68638`. Compare the complete file at that commit with the recorded bytes if there is a version discrepancy.

## Catch the wrong result

Reverse the two locations while retaining all values. Check that the reader call count stays zero for the rejected input.

[Run the source checks](verify.md) · [Plan an integration](use.md)
