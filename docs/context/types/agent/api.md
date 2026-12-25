# Source map · @fjell/types 5.0.0

Resolve `@fjell/types` in the consuming workspace. Check the exact export map, declarations and ESM entry point before generating an import.

## Start here

- [`PriKey`](https://github.com/fjellgrunn/types/blob/33d0bcf046746e91f8fee864c3bb07fd0815b86b/src/key/Primary.ts#L3) · declaration
- [`ComKey`](https://github.com/fjellgrunn/types/blob/33d0bcf046746e91f8fee864c3bb07fd0815b86b/src/key/Composite.ts#L4) · declaration
- [`Item`](https://github.com/fjellgrunn/types/blob/33d0bcf046746e91f8fee864c3bb07fd0815b86b/src/item/Item.ts#L14) · declaration
- [`isPriKey`](https://github.com/fjellgrunn/types/blob/33d0bcf046746e91f8fee864c3bb07fd0815b86b/src/operations/Operations.ts#L646) · declaration
- [`isComKey`](https://github.com/fjellgrunn/types/blob/33d0bcf046746e91f8fee864c3bb07fd0815b86b/src/operations/Operations.ts#L671) · declaration

Use a primary key for the account and a composite key for its entry. Model the ordered parents in the generic arguments. The shape predicates can narrow a union. Add domain checks for the actual parent kinds before accepting JSON.

Use these anchors to inspect the declarations and the relevant examples in a single revision. A file path is a reference for reading source. It does not grant a supported deep import. Confirm argument and return types before editing the caller.

## Read a check before implementing

- [`keys`](https://github.com/fjellgrunn/types/blob/33d0bcf046746e91f8fee864c3bb07fd0815b86b/tests/key/keys.test.ts#L13)
- [`UUID type`](https://github.com/fjellgrunn/types/blob/33d0bcf046746e91f8fee864c3bb07fd0815b86b/tests/key/keys.test.ts#L14)
- [`should accept valid UUID format`](https://github.com/fjellgrunn/types/blob/33d0bcf046746e91f8fee864c3bb07fd0815b86b/tests/key/keys.test.ts#L15)
- [`should handle UUID with different characters`](https://github.com/fjellgrunn/types/blob/33d0bcf046746e91f8fee864c3bb07fd0815b86b/tests/key/keys.test.ts#L29)
- [`PriKey interface`](https://github.com/fjellgrunn/types/blob/33d0bcf046746e91f8fee864c3bb07fd0815b86b/tests/key/keys.test.ts#L35)
- [`should create primary key with UUID`](https://github.com/fjellgrunn/types/blob/33d0bcf046746e91f8fee864c3bb07fd0815b86b/tests/key/keys.test.ts#L36)

The [reference file](https://github.com/fjellgrunn/types/blob/33d0bcf046746e91f8fee864c3bb07fd0815b86b/tests/key/keys.test.ts) comes from `33d0bcf046746e91f8fee864c3bb07fd0815b86b`. Its SHA-256 is `fc37d4fc12a70d201b991f237ca556c4353fb9e46f4d3a6e9bfe175b224b0e22`. Compare the complete file at that commit with the recorded bytes if there is a version discrepancy.

## Catch the wrong result

Feed the text "0" to a numeric contract. Reject it or keep it distinct under an explicitly mixed contract. A truthiness check that drops 0 fails.

[Run the source checks](verify.md) · [Plan an integration](use.md)
