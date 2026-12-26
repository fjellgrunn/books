## Introduction | Rust Item contracts and SQL stores

Fjell for Rust represents application records as Items with typed keys, event metadata and application fields. Build an independent key with `Key::new` from `fjell_types`. Use `child` to add a local ID beneath an existing parent key.

Import `Reader` from `fjell_core` and call `get(&key)` on a mutable store. It returns `Result<Option<Item>>`. `Store` adds conditional writes and `Collection` lists children. This volume runs those contracts against `MemoryStore` and `SqliteStore`.

The SQL adapter uses the connection or transaction supplied by the caller. PostgreSQL has a separate feature and driver. Use Rust 1.89 or later, Cargo, Git and a C compiler for the bundled SQLite dependency. The book binaries require no database server.

## First read | Run three lookups by key

Use Git, Cargo and Rust 1.89 or later. A C compiler builds the bundled SQLite dependency. If setup is complete, use only the last command from `examples/rust`.

```sh
git clone -b v0.4.0 https://github.com/fjellgrunn/books
cd books/examples/rust
cargo run --quiet --locked --bin first
```

### Expected output

```output
1250
900
missing
```

{{rs-read}}

The binary reads `MemoryStore`. A/0 and B/0 have different amounts. A/1 is absent.

## Types | Construct a contained key

`Key::new` constructs the parent. Call `child` with the contained kind and local ID. The `?` propagates a key construction error, and the integer argument keeps zero numeric.

{{rs-key}}

`include_str!` embeds the fixture at compile time. `loads` decodes two accounts and two entries for `MemoryStore::from_items`.

{{rs-load}}

## Reading | Handle Result and Option separately

Import `Reader` from `fjell_core`. A function taking `&mut impl Reader` can borrow any store implementing that trait. It borrows a key and receives an owned Item when present.

{{rs-find}}

| Result from get | Action |
| --- | --- |
| Ok(Some(row)) | Read the amount. Zero cents is valid. |
| Ok(None) | Report that the key has no record. |
| Err(error) | Propagate the error with the question mark. |

This helper tests trusted fixture rows. For external data, handle a missing or mistyped amount inside a present Item as an invalid field, not an absent record.

## Writing | Reject an existing key on create

Run the duplicate, replace and remove example in memory and SQLite. Build a candidate from a copy of the original Item data and change the amount and update event while preserving identity.

```sh
cargo run --quiet --locked --bin edits
```

{{rs-candidate}}

{{rs-duplicate}}

`Store::create(&item)` rejects an existing key with `Error::Duplicate`. Read the original after the attempted duplicate.

## Writing | Conditional replace and remove

Pass the borrowed original and candidate to `replace`. The first call commits 1300. A second call still using the old snapshot returns `Error::Conflict`.

{{rs-stale}}

`remove(&expected)` also compares the snapshot. Verify stale removal fails, current removal succeeds and the other parent retains its entry.

{{rs-remove}}

Reload current state before deciding whether to retry. A fresh precondition alone does not make an old edit valid.

## SQLite | Supply a connection to SqliteStore

The generic `exercise` accepts a `Store`. Run it with a `MemoryStore` seeded from the fixture. Then initialize the SQL adapter using a `rusqlite` connection and create the same initial Items.

{{rs-memory}}

{{rs-sql}}

! rust | A hot piece of metal being shaped on an anvil | The operations are checked against both stores. The caller controls the transaction only for the SQLite run.

## SQLite | Verify rollback and commit

Wrap the first set of writes in a transaction, roll it back and re-read all four Items. In a new transaction, repeat the writes and commit. The program verifies that only A/0 is removed.

{{rs-rollback}}

{{rs-commit}}

### Expected output

```output
memory ok
rollback restored all four records
commit removed only A/0
```

## Dependencies | Locate the pinned Rust API

From the books root, use the guide reader with Python 3.11 or later. The guide identifies the relevant API and evidence revision. Confirm the resolved source in `examples/rust/Cargo.lock`.

```sh
python3 scripts/brief.py rust-core --section api
python3 scripts/brief.py rust-lib-sql --section use
```

The Cargo package is `fjell-lib-sql`, the Rust import is `fjell_lib_sql` and the source repository is `rust-lib-sql`. Check enabled features before assuming the crate exports an adapter.

> Optional agent exercise | Read the pinned trait and one caller. Report the package, revision, enabled feature and read signature without changing the lockfile.

## Dependencies | Inspect features and duplicate crates

Run these commands in `examples/rust`. The inverse feature tree shows which dependency enabled SQLite. Multiple package sources or versions can produce distinct Rust types with the same spelling.

```sh
cargo tree --locked -e features -i fjell-lib-sql
cargo tree --locked -d
cargo check --locked --all-targets
```

Use the first diagnostic and Cargo package IDs to locate both definitions. Preserve the lockfile for reproduction. Checking all host targets does not cross-compile or execute browser code.

## Exercise | Validate a fallible optional amount

Extend the read helper in a disposable binary to return a fallible optional integer. Preserve zero, report a valid missing Item separately and reject a present Item with an invalid amount.

Use a string containing digits as a negative case. Compare the implementation with `amount` in `src/bin/batch.rs`. Keep backend failure distinct from a successful miss.

## Ownership | Distinguish receiver, key and result

The mutable receiver permits the implementation to advance driver state or borrow a transaction. The call borrows its key. A successful result owns its Item independently of those two borrows.

```text
&mut reader    exclusive access during the call
&key           shared access to the lookup value
Option<Item>   a value the caller can keep
```

Retain the first snapshot across another store call for a later precondition. Return an owned integer if the caller needs only the amount. A field borrowed from a temporary Item cannot outlive the Item.

## Interfaces | Use the narrowest caller contract

Choose a bound from the actual operations used by the caller. In the pinned version `Collection` extends `Store` and `Store` extends `Reader`. `Collection` therefore grants access to write methods in Rust code.

| Required operation | Smallest useful bound here |
| --- | --- |
| Fetch one complete Item | `Reader` |
| Compare and replace a saved Item | `Store` |
| List direct children under a key | `Collection` |

For a read-only report, pass authorized rows or expose a restricted interface if the caller should not receive a store. Enforce permissions at the service and database boundaries independently of Rust trait bounds.

## Decoding | Missing, invalid and failed reads

`store.get(key)?` propagates backend errors and leaves an `Option<Item>`. On a hit, validate the amount before returning it. Avoid `.ok().flatten()` when backend failure must remain distinguishable from absence.

| Input | Outcome of the amount helper |
| --- | --- |
| A record with zero cents | `Ok(Some(0))` |
| No Item at this key | `Ok(None)` |
| A record with a text amount | `Err(Error::Invalid("cents"))` |
| A failed query | The adapter error propagates |

Inject `"cents": "0"` in a disposable fixture and require rejection. Check that numeric zero remains present. A cache should not retain a failed read as a successful negative result.

## Decoding | Enforce a portable numeric range

The request list decodes into `Vec<(String, i64)>`. After decoding, enforce the accepted account and ID range. This fixture's maximum is 9,007,199,254,740,991 so the ID can round-trip through JavaScript numbers.

```json
[["A", 0], ["B", 0], ["A", 1], ["A", 0]]
```

Test numeric zero, the last allowed integer, the first rejected integer, `false`, quoted zero and a fraction. A text ID would require a different key contract across callers. A real HTTP route should bound body size and row count before allocating a large list.

## Authorization | Pass the grant independently

Use a trusted grant supplied separately from the validated batch. Check it before calling the mutable reader closure. The request can name several accounts and cannot authorize itself.

{{rs-batch}}

A denied slot produces an empty result. A failed authorized read ends the batch. The closure can own a connection or record attempts without giving the request decoder access to either.

## Authorization | Verify the actual lookup trace

Record complete keys passed to the reader. The direct loop for an A grant reads A/0 twice and A/1 once. It never reads B/0, even though B/0 exists.

{{rs-spy}}

```sh
cargo run --quiet --locked --bin batch
cargo test --locked --bin batch
```

Test B as the grant too. The exact call count describes the loop. A future batch optimization still needs the separate assertion that denied keys never reach the reader.

## Authorization | Verify denied and failed read paths

The denied case uses a closure that panics if called. The allowed failure case returns a known error and verifies its original variant and reason.

```sh
cargo test --locked --bin batch denied_requests
cargo test --locked --bin batch invalid_ids
```

> Optional agent exercise | Fail the second authorized read in a three-read sequence. Assert that the third call does not happen and the original error is returned.

The function drops its local partial result on error. It cannot undo reads already performed.

## Identity | Build nested parent keys

A primary Item is keyed independently. A contained Item needs its local ID and all parent locations. A contained parent can itself have children. Calling `child` constructs the path from the outside in. `loc()` returns nearest parent first.

### Worked example

@ Team / harbor > Season / "2026" > Registration / 0

{{original-season}}

For a registration below a season, expect season then team in `loc`. Applying `parent()` twice recovers the original team key.

## Identity | Current records and events

A relationship record can reference an independent entity without sharing its key or lifecycle. A completed event can retain a distinct record of a field that changes on the current relationship.

### Worked example

| Fact | Place to look |
| --- | --- |
| Who is the player? | The player PItem reached by reference |
| Who is registered this season? | Children of the full season key |
| What shirt was worn in match m42? | The value saved on the appearance |

Harbor's current registration changes from 7 to 17. The completed match appearance remains 7. Trace the appearance and registration with their complete keys before following the independent player reference.

## Validation | Validate Items with StoreCodec

`StoreCodec` validates the snapshot before writes. `Item::new` checks general Item structure. The domain adds separate constraints on application fields.

```sh
cargo run --quiet --locked --bin guarded
```

```output
Harbor 17 | Summit 7 | match 7 | stale edit refused
```

{{original-corrected}}

The roster example preserves the player reference when editing the shirt and update event. The codec rejects a structurally valid candidate with shirt 100 because the fixture domain allows only 1 through 99.

## Verification | Check keys and references

Run the same generic check against memory and SQLite transactions. Compare full keys before a write and verify that the returned Items have the distinct references expected at those keys.

### Worked example

{{original-observe}}

Both returned registrations have shirt 7. That field alone does not verify the parent scope. Replace the second team with the first in a disposable test and identify which key or reference comparison fails.

## Queries | Page by kind and full parent key

`children` takes a kind, optional full parent, limit and offset. Passing `None` selects primary records of that kind. Filter at the store boundary before applying the page size.

```text
store.children("registration", Some(&home), 4, 0)?
```

For this fixture, compare two pages of two with one page of four under the same season. Repeat for the other team and check that the full keys are disjoint. The API orders by key token. A different display sort must order the eligible set before paging.

## Concurrency | Guard competing replacements

Validate both proposed Items before attempting the conflicting writes. A valid candidate can still fail because its expected snapshot is no longer current.

{{original-compete}}

The fixture writes 17 first and rejects 19 with `Conflict`. Both candidates have the same update event time. Reverse the order in a test and verify the complete winner, not just its timestamp.

## SQLite | Guard UPDATE by stored body

The adapter stores the full key token, kind, parent token and body. It decodes the saved body and compares the Item with the caller's expectation. The conditional update uses the exact stored text to catch a change between comparison and write.

```sql
UPDATE fjell_items
SET body = ?
WHERE token = ? AND kt = ?
  AND owner = ? AND body = ?
```

The adapter checks affected rows. If nothing matches, it reports a conflict. Updating by token alone would allow a concurrent replacement to be lost. A byte-for-byte restoration can still evade value comparison. Use an independent revision if intervening changes matter.

## SQLite | Test two independent connections

The race test opens two connections to a temporary SQLite file. Both prepare from the old Item before either reaches the write. A shared barrier releases both attempts.

{{original-racing}}

```sh
cargo test --locked --bin guarded two_connections
```

Only `Conflict` is the expected loss. The busy timeout gives a competing write time to finish. Any other driver error fails the test. Either candidate may win.

## SQLite | Reopen and verify committed state

Count one successful replacement and join both threads. Reopen the database in a fresh connection and compare every row against the original set with one winning Item substituted.

@ Join / One winner > Reopen / Fresh handle > Compare / Every row

The sibling registration and completed appearance remain unchanged in the fixture. The check verifies visibility across connections. It does not simulate a crash, recovery or power-loss durability.

## Transfer | Copy and verify a single Item

`copy_verified` from `fjell_core` borrows a mutable source `Reader`, a mutable destination `Store` and a key. It checks source identity, attempts creation and compares readback from both stores. Use authoritative readers for these comparisons.

```sh
cargo run --quiet --locked --bin transfer
```

```output
Drift rolled back, retry matched, divergence refused
```

The helper leaves the source record in place. It does not transfer write authority or make two stores commit atomically.

## Transfer | Detect source drift deterministically

Use a `Reader` whose result varies by call count. This supplies a reproducible change between the helper's first and second source reads without depending on timing.

{{rs-drift}}

Both Items have the same key and event times. The stub changes only `cents`, so the test compares full snapshots rather than timestamps. A different returned key exercises a separate identity check. Keep the actual two-connection test independent of this stub.

## Transfer | Roll back a partially applied copy

Give the SQLite adapter a borrowed transaction and copy from the changing source. The conflict occurs after the old Item was inserted. Inspect that staged value before rolling the transaction back.

{{rs-unwind}}

The caller retains transaction control. Verify the record is absent through the original connection after rollback. With a nontransactional destination, reconcile observed versions. Blind deletion can remove a later writer's value.

## Transfer | Classify a retry and a divergence

Copy the parent and entry explicitly. A call for one key does not copy related records. An initial create returns true. A matching retry returns false and preserves the stored value.

{{rs-transfer}}

The example then changes the source to 1300. The divergent retry fails, leaving the destination at 1250. Define which store owns writes before attempting any reconciliation.

## Migration | Verify a consistent collection copy

A scan that reads across a concurrent transaction can produce a set that never existed together. Use a database snapshot or pause writes. Verify required parents and references and compare both key sets and complete payloads.

| Boundary | Evidence to retain |
| --- | --- |
| Before | Source snapshot ID, complete keys and total cents |
| During | Successful creates, identical replays and conflicts |
| After | Key comparison, total and reference checks at one boundary |

Keep the original read authority until verification succeeds. Define how to resume and classify unexpected destination rows. Matching aggregates are a secondary check and do not prove that data stayed under the correct keys.

## Storage | Check physical keys per adapter

The separate `rust-lib-fs` adapter derives a sharded file path from the complete key token. It stores the full logical key in the body for identity checks. The adapter assumes a trusted directory and cooperating writers.

@ Full key / Both parents > Adapter / Local path > File / Full Item

An object store uses different write conditions, such as an object generation. Test duplicate create, stale replace and full-key readback against the chosen backend. The SQLite exercise does not establish filesystem or object-storage guarantees.

## PostgreSQL | Item and relational tables

The pinned `PostgresStore` uses an adapter-owned `fjell_items` table holding token, kind, owner and body. The owner index supports direct-child queries. This is distinct from mapping Items onto existing application tables.

| Starting point | First implementation step |
| --- | --- |
| New isolated Item collection | Read the adapter's table and index definitions. |
| Existing normalized schema | Map keys to primary and foreign key columns. |
| Existing read-only report | Project explicit fields from a view and test scope. |

For a relational schema, specify unique constraints for the full identity and map references and event times explicitly. An adapter that initializes `fjell_items` does not write joins for existing account and entry tables.

## PostgreSQL | Use one transaction handle

Enable the `postgres` feature in a separate integration project. `PostgresStore` borrows a mutable `postgres::GenericClient`. Pass a transaction when all writes need the same commit boundary.

```text
Acquire one client
  Begin a transaction
    Borrow it for a store
    Read, validate and replace
  End the borrow and commit
Read again through a fresh client
```

Ensure each helper uses that handle rather than acquiring a different pool connection. Inject failure between two writes and verify neither is visible afterward. Record server version, isolation and errors. SQLite conflict behavior is not evidence for PostgreSQL transaction behavior.

## Application example | Run the PostgreSQL demo

The companion `fjellgrunn/example-rust-react` project supplies a Rust service, PostgreSQL storage and a React statement view. Use a fresh checkout with Docker Compose v2, Git, Node.js 24 and Rust. Follow its local synthetic setup.

```sh
git clone https://github.com/fjellgrunn/example-rust-react
cd example-rust-react
git rev-parse HEAD
docker compose up -d --wait
npm --prefix web ci
npm --prefix web run build
cargo run --locked
```

Open `http://127.0.0.1:4317/`. The hosted preview uses memory and does not verify persistence. Record the local source revision. Stop the server and run `docker compose down` when finished. The volume remains for later runs.

## Application example | Read a REST Item by full key

With the local companion service running, bind the demo principal to account `acct-7` and identify an entry by account, statement month and numeric local ID.

```sh
root=http://127.0.0.1:4317/api/accounts
path=acct-7/statements/2026-11/entries/0
curl -fsS -H 'X-Fjell-Demo: ledger' "$root/$path"
```

Expect numeric key zero, statement and account locations, and −1250 minor units for the purchase. Check account authorization, ID parsing and returned projection in `src/api.rs`, `src/data.rs` and `src/projection.rs`. The demo header is not production authentication.

## Application example | Compare the GraphQL projection

Use `docs/schema.graphql` and the request in `docs/interfaces.md` to submit this selection. The nested merchant can be absent or unavailable under the access policy.

```text
query {
  statement(account: "acct-7", month: "2026-11") {
    entries {
      key { kt pk loc { kt lk } }
      amountMinor category revision
      merchant { name }
    }
  }
}
```

Check GraphQL errors before comparing the result. At the same database state, find entry zero by full key and compare amount, category and revision with REST. Confirm the schema and selected response do not expose the internal memo.

## Application example | Submit a stale write

Load the same entry revision in two clients. Commit one edit and submit the other using the original revision. The expected conflict prevents the second edit from overwriting the first.

| Action | Expected observation |
| --- | --- |
| Save a new category through REST | The saved revision advances by one. |
| Submit a different category with the old revision | GraphQL returns the code `CONFLICT`. |
| Read again through either API | The REST category survives and the amount is unchanged. |

Use `docs/interfaces.md` to submit an explicit old revision if the UI refreshes. Reverse the transports and expect HTTP 409 for stale REST. Verify the winning revision from a fresh read. Keep unsaved form state distinct from confirmed data.

## Application example | Measure scoped reference reads

The companion statement projection uses four scoped reads for account, statement, entries and a small public merchant directory. It avoids one lookup for each repeated merchant reference.

@ Statement / One scope > Entries / Shared merchants > View / Selected fields

Measure query count and rows read as entry count and distinct references grow. An entire directory remains appropriate only while it is small and visible to the caller. Otherwise fetch distinct permitted reference keys in bounded groups and preserve the projection.

## Runtime | Limit blocking database work

The companion async handlers use the synchronous PostgreSQL client inside `spawn_blocking`. Its `run` method acquires a permit first. The blocking task owns the permit while it connects and completes the operation in a transaction.

| Resource | What limits it |
| --- | --- |
| Concurrent blocking work | The available permits |
| Waiting for a database lock | A local lock timeout |
| Running an SQL statement | A local statement timeout |

The sample uses repeatable read. A disconnected caller cannot assume the task stopped or that the write did not commit. Inspect the committed revision before retrying. Budget connections and shutdown independently of request timeouts.

## Runtime | Verify the build target

Keep native database access on the server. Check which Cargo features and targets compile shared domain code and which artifacts run in the browser.

| Work | Where to test |
| --- | --- |
| Validate a key and project a fixture | A portable crate on each supported target |
| Open SQLite or connect to PostgreSQL | A native process with that driver |
| Load a Wasm module and display rows | The browser with the deployed assets |

A host `cargo check` does not exercise a browser loader. A WebAssembly build does not show that the server serves matching assets. Verify requested asset paths, response types and rendered data in a clean browser when that target is part of the application.

## Verification | Compare portable batch results

Run the Rust program and the shared Python checker from `examples/rust`. Use Python 3.11 or later. Inspect either command's failure before interpreting the result.

```sh
cargo run --quiet --locked --bin batch > answer.json
python3 ../check_answer.py answer.json
```

The checker covers twelve positions, including two grants and the zero amount. It rejects wrong types and extra properties. Pair output checks with the read trace because matching JSON does not prove correct authorization. Remove the generated answer file afterward.

## Verification | Check the Rust toolchain

From `examples/rust`, run the formatter, lints and tests with the recorded Rust toolchain and pinned dependencies. Record command exit statuses and any untested resources.

```sh
cargo fmt --check
cargo clippy --locked --all-targets -- -D warnings
cargo test --locked
cargo run --quiet --locked --bin guarded
cargo run --quiet --locked --bin transfer
```

Local tests cover synthetic data and SQLite connections. They do not start the companion PostgreSQL server. The REST, GraphQL and React checks require that separate environment.

## Exercise | Stop on the first read error

Use grant A. A/0 returns zero, B/0 is denied, A/1 fails and A/2 must never run. Use a reader that records its complete keys and fails on its second actual call.

```json
[["A", 0], ["B", 0], ["A", 1], ["A", 2]]
```

Assert the original error, no partial successful response and the exact call sequence. The position of an authorized call in that sequence differs from its position in the request list.

## Worked answer | Assert the failure and call order

`stops_at_failure` in `src/bin/batch.rs` injects a recognizable failure on the second actual read and checks that the caller receives the same reason.

{{rs-short}}

`a` is the account A key. Compare the complete trace, including order.

{{rs-check}}

Run `cargo test --locked --bin batch stops_at_failure`. A retry would add a call. A late permission check would put B in the trace even if the final error appeared correct.
