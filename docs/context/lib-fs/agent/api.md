# Source map · @fjell/lib-fs 5.0.1

Resolve `@fjell/lib-fs` in the consuming workspace. Check the exact export map, declarations and ESM entry point before generating an import.

## Start here

- [`createContainedFilesystemLibrary2`](https://github.com/fjellgrunn/lib-fs/blob/0a0c2c0aad95726b12854fa537a1c7c0599caab7/src/FilesystemLibraryFactory.ts#L94) · declaration

Start with a private temporary directory and read back through the library operations. Test the same local ID under another parent. On a duplicate compare content before deciding whether the earlier attempt succeeded.

Use these anchors to inspect the declarations and the relevant examples in a single revision. A file path is a reference for reading source. It does not grant a supported deep import. Confirm argument and return types before editing the caller.

## Read a check before implementing

- [`Contained Items - create operation`](https://github.com/fjellgrunn/lib-fs/blob/0a0c2c0aad95726b12854fa537a1c7c0599caab7/tests/operations/contained-create.test.ts#L20)
- [`should create contained item in specific location`](https://github.com/fjellgrunn/lib-fs/blob/0a0c2c0aad95726b12854fa537a1c7c0599caab7/tests/operations/contained-create.test.ts#L53)
- [`should create nested directories automatically`](https://github.com/fjellgrunn/lib-fs/blob/0a0c2c0aad95726b12854fa537a1c7c0599caab7/tests/operations/contained-create.test.ts#L70)
- [`should be retrievable after creation`](https://github.com/fjellgrunn/lib-fs/blob/0a0c2c0aad95726b12854fa537a1c7c0599caab7/tests/operations/contained-create.test.ts#L89)
- [`should handle custom pk`](https://github.com/fjellgrunn/lib-fs/blob/0a0c2c0aad95726b12854fa537a1c7c0599caab7/tests/operations/contained-create.test.ts#L117)

The [reference file](https://github.com/fjellgrunn/lib-fs/blob/0a0c2c0aad95726b12854fa537a1c7c0599caab7/tests/operations/contained-create.test.ts) comes from `0a0c2c0aad95726b12854fa537a1c7c0599caab7`. Its SHA-256 is `c745aa9fce692bd77c9e656a5c0abea2f0a32822fa0ae9ba7889fce7a95da5d3`. Compare the complete file at that commit with the recorded bytes if there is a version discrepancy.

## Catch the wrong result

Race two creates for the same address with different amounts. Require a single winner and an unchanged winner on a subsequent duplicate.

[Run the source checks](verify.md) · [Plan an integration](use.md)
