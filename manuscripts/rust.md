## Start | Read an entry

Run three lookups against a memory store. Entry 0 has 1250 cents in account A and 900 in B. Entry 1 is absent.

Use Git, Cargo, Rust 1.89 or later and a C compiler for the bundled SQLite driver. If you have the Quick Start project open in `examples/rust`, run only the last command.

```sh
git clone -b v0.2.0 https://github.com/fjellgrunn/books
cd books/examples/rust
cargo run --quiet --locked --bin first
```

### Expected output

```output
1250
900
missing
```

These calls are in `src/bin/first.rs`. Select the file name above a listing to see the whole program.

{{rs-read}}

## Types | Build the key

Import `Key`, `Result` and `loads` from `fjell_types`. A key for a contained entry starts with the account. Use `child` to add the local number.

{{rs-key}}

The question mark propagates a failed account key. The function returns the result of constructing the child. Passing an integer argument keeps zero numeric.

### Load the four sample Items

{{rs-load}}

`include_str!` embeds the file at compile time. `loads` parses the two accounts and two entries. `MemoryStore` comes from `fjell_lib`.

@ Account / A > Entry / 0 > Cents / 1250

## Reading | Handle a missing record

Import `Reader` from `fjell_core`. A function that takes `&mut impl Reader` can read from any store that implements the trait.

{{rs-find}}

| Result from get | Action |
| --- | --- |
| Ok(Some(row)) | Read the amount. Zero cents is valid. |
| Ok(None) | Report that the key has no record. |
| Err(error) | Propagate the error with the question mark. |

The example reads trusted sample rows. For external data, validate the field type before doing arithmetic. A missing field inside an existing record requires separate handling.

## Writes | Try a duplicate create

Run the second example from the same folder. It checks the same writes in memory and in SQLite.

```sh
cargo run --quiet --locked --bin edits
```

Start with the Item for A/0. Keep the original for comparison. Update a copy, including its event time.

{{rs-candidate}}

The key already exists. `create` must report `Duplicate` and preserve the stored value.

{{rs-duplicate}}

## Conflicts | Replace and remove

The `Store` trait takes the old Item as the expected version. Replace 1250 with 1300. A second call based on 1250 must fail.

{{rs-stale}}

A stale delete should fail for the same reason. Only a delete based on the saved version should succeed. Here `b` is the key for B/0 and `sibling` is its original value.

{{rs-remove}}

> Handling a conflict | Read the latest version before deciding whether to apply the change. An automatic retry with a new expected value could discard another writer's work.

## SQLite | Reuse the write checks

The `exercise` function in `src/bin/edits.rs` takes `&mut impl Store`. It runs the duplicate, replacement and deletion checks. Start with the in-memory implementation.

{{rs-memory}}

Now create a temporary SQLite database. `SqliteStore` comes from `fjell_lib_sql` and `Connection` from `rusqlite`. Save the original four records.

{{rs-sql}}

! rust | A hot piece of metal being shaped on an anvil | The function runs unchanged against both stores. Only SQLite participates in the transaction on the next page.

## Transactions | Roll back or commit

Begin a transaction, run the writes and undo them. Read every original Item through the connection after rollback.

{{rs-rollback}}

Repeat the writes in a fresh transaction. Commit them and check that A/0 is gone. The program also checks the three other Items.

{{rs-commit}}

### Expected output

```output
memory ok
rollback restored all four records
commit removed only A/0
```

This example uses one connection. To test concurrent writers, run `cargo test --locked`. The separate race test opens two SQLite connections.
