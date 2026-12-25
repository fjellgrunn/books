## Introduction | Let the types guide the work

A compiler can tell an agent that an argument has the wrong type. It cannot tell you that an update reached the wrong team or that a retry repeated a side effect. For those questions you need a contract and a counterexample.

We will read a Fjell key, distinguish absence from failure and apply conditional writes to a memory store and a SQLite database. Then we will ask what would change at a service boundary, where the caller may disappear before the transaction finishes.

> First prompt | Read the public signatures used by this binary. Mark which values the caller owns and which it borrows. For each fallible operation, predict one error worth preserving all the way to the caller. Do not edit the code yet.

Use Rust 1.89 or later, Cargo, Git and a C compiler. The examples use local storage. The locked dependencies and enabled features are part of the evidence. A successful host build alone says little about a browser or a different database driver.

## First read | Read an entry

Run three lookups against a memory store. Entry 0 has 1250 cents in account A and 900 in B. Entry 1 is absent.

Use Git, Cargo, Rust 1.89 or later and a C compiler for the bundled SQLite driver. If you have the Quick Start project open in `examples/rust`, run only the last command.

```sh
git clone -b v0.3.0 https://github.com/fjellgrunn/books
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

Run `cargo test --locked` for the race test with two SQLite connections.

## Orientation | Find the exact crate

You have just run a working example. Now give your coding agent enough information to extend it. Start in the root of the books checkout. The helper uses Python 3.11 or later. Each printed path points into the revision used for this edition.

```sh
python3 scripts/brief.py rust-core --section api
python3 scripts/brief.py rust-lib-sql --section use
```

Cargo uses the package name `fjell-lib-sql`. Rust spells the crate `fjell_lib_sql` in a `use` statement. The Git repository is `rust-lib-sql`. An agent that searches for only one spelling can miss the implementation or invent a package source.

> Prompt for Claude Code | Read the manifest, lockfile and the two guides above. Identify the package, revision, features and public trait needed for a read by key. Cite the definition and one caller. Leave the dependency files untouched.

If you have no Python interpreter, read `docs/context/rust-core/agent/api.md` directly and compare its revision with `examples/rust/Cargo.lock`.

## Orientation | Check the feature graph

A familiar type can disappear because the crate was built with the wrong features. From `examples/rust` inspect the package that supplies the SQL driver and the packages that enabled it. Keep the lockfile fixed.

```sh
cargo tree --locked -e features -i fjell-lib-sql
cargo tree --locked -d
cargo check --locked --all-targets
```

The inverse tree should show the SQLite feature. The second command reports packages built in multiple versions. Two definitions of `Key` from different sources can have identical fields yet remain different Rust types. A conversion through JSON can hide the reason a trait bound failed.

> Agent brief | If compilation fails, quote the first diagnostic. Trace both type definitions to their package IDs in Cargo metadata. Propose the smallest change that restores one identity. Ask before changing a revision.

The last command checks local targets such as binaries and tests. It uses the selected compilation platform. Cross-compilation needs a separate target check.

## Orientation | Give ChatGPT a bounded task

For a conversation without repository access, provide the relevant definition, a caller and an observed result. Upload the API guide, `first.rs` and a synthetic fixture. Leave out the working directory, registry configuration and any live account data.

> Paste into ChatGPT | A read currently prints an amount or the word missing. Design a helper returning a fallible optional integer. Preserve a real zero and reject a malformed amount. Show the changes in this one binary, a test for each outcome and the command I can run. Cite the supplied signature for get. Label any assumption you could not verify.

### Read the proposed diff

Expect one additional distinction. If the Item exists but its field is invalid, a caller must be able to tell that apart from an absent Item. Ask which line rejects a string containing digits. In a second pass compare the answer with `amount` in `src/bin/batch.rs`.

## Ownership | Separate the two borrows

The receiver in `Reader::get` is mutable. A client can advance protocol state or participate in a transaction while performing a read. The caller also lends a key for the duration of the call. The returned Item, if present, is owned.

```text
&mut reader    exclusive access during the call
&key           shared access to the lookup value
Option<Item>   a value the caller can keep
```

That last property makes the stale write exercise possible. We retain the first value, read again and present the original as an expectation. We can still use both snapshots after the borrow of the store ends.

> Review question | If an assistant proposes storing a reference to a field of a temporary Item, ask which binding keeps that Item alive until the field is consumed.

Prefer returning an owned integer for an amount. It is small, easy to compare and carries no dependency on the lifetime of a database client.

## Ownership | Choose a trait by evidence

Consider a function that displays a balance, a second that changes it and a third that exports entries under one account. List the operations each calls before writing a generic signature.

| Required operation | Smallest useful bound here |
| --- | --- |
| Fetch one complete Item | `Reader` |
| Compare and replace a saved Item | `Store` |
| List direct children under a key | `Collection` |

The bounds are cumulative. In the pinned release `Collection` extends `Store` and `Store` extends `Reader`. A generic export bound by `Collection` therefore has access to writes too. This matters when the user meant to delegate only a report.

> Agent brief | Design the report around a function that yields already authorized rows. Keep the collection handle inside a trusted caller. Demonstrate the report with a slice of synthetic Items.

A narrow Rust interface helps reviewers see intended use. Enforce actual permission at the service and database boundaries as well.

## Decoding | Preserve the three outcomes

The expression `store.get(key)?` removes one layer of the return type. An error leaves the current function immediately. A successful lookup leaves an `Option<Item>` to inspect. There is still work to do after finding a row.

| Input | Outcome of the amount helper |
| --- | --- |
| A record with zero cents | `Ok(Some(0))` |
| No Item at this key | `Ok(None)` |
| A record with a text amount | `Err(Error::Invalid("cents"))` |
| A failed query | The adapter error propagates |

An agent may suggest chaining `.ok().flatten()` to simplify the first expression. That loses the information needed to distinguish a failed backend from a successful miss. A cache could then retain the failure as an empty result.

### Try a small mutation

In a temporary checkout give the helper a row with `"cents": "0"`. Predict which branch runs. Confirm the original fixture still yields numeric zero in the edited copy used by `batch`.

## Decoding | Define the wire limit

A request is a list of account and entry pairs. Deserializing into `Vec<(String, i64)>` checks the shape and rejects fractional values. A second check enforces a rule shared with the JavaScript caller. The largest acceptable ID here is 9,007,199,254,740,991.

```json
[["A", 0], ["B", 0], ["A", 1], ["A", 0]]
```

An integer can fit in Rust yet fail to survive a round trip through a JavaScript number. If the business needs larger identifiers, define a text identifier contract and migrate each endpoint deliberately. Converting only the incoming request to a string changes the Fjell key.

> Prompt for a test | Use the requests function in batch.rs. Test zero, the last accepted integer and the first rejected integer. Repeat with false, a quoted zero and a fractional number. Explain which layer rejects each case.

An HTTP service also needs a body size and row count limit before allocating a large request.

## Authorization | Keep the grant separate

A request can name several accounts. The grant in this exercise names one account. It is supplied independently by the trusted caller. Read the loop before inspecting its tests.

{{rs-batch}}

A denied slot becomes empty and the loop continues. An error from an allowed read ends the whole batch. The closure accepts repeated mutable calls, so it can own a connection or record observations. Neither responsibility belongs in the request decoder.


## Authorization | Record attempted reads

Two implementations can return the same four values while one quietly fetches a row outside the grant. Inspect the calls separately. Here `first` is A/0 and `absent` is A/1. The sample includes a request for B/0 in the second position.

{{rs-spy}}

An empty result at position two says nothing about whether the program tried to read B. The second assertion provides the missing observation. Run the test for the opposite grant too. Only B/0 should reach the reader.

```sh
cargo run --quiet --locked --bin batch
cargo test --locked --bin batch
```

Each occurrence of A/0 causes a read here. Treat that count as a property of this implementation. A later optimization needs an updated cost test and the same scope guarantee.

## Authorization | Exercise a failure path

In a denied request the reader must never be called. In an allowed request the reader can fail. The tests in `batch.rs` exploit the fact that a closure can return an error without connecting to a database.

```sh
cargo test --locked --bin batch denied_requests
cargo test --locked --bin batch invalid_ids
```

The first test uses a closure whose body is `unreachable!()`. A denial returned after reading would panic inside that closure. The second test returns a known error on an allowed key and checks the error variant and reason.

> Agent exercise | Create a three-request test where the second authorized call fails. Count reads and prove the third request never reaches the closure. State what happens to the first result. Do not change the response type.

A caller receives one error because the local result vector is dropped on return. Any I/O already performed remains observable. This distinction matters if someone turns the loop into a write operation.

## Modeling | Use two levels of containment

Now switch from entries to season rosters. The model in `fixtures/cup.json` gives each team a season with a text ID. A season contains registrations with numeric IDs. Different teams can reuse the same season and registration numbers.

@ Team / harbor > Season / "2026" > Registration / 0

A team is a primary Item, or PItem. Its key stands on its own. A registration is a contained Item, or CItem. Its key needs the full parent path. A season plays two roles. It lives under a team and also owns the registrations listed for that season.

{{original-season}}

Repeated calls to `child` build the path from the outside in. Read `loc()` on the registration and expect the season first, then the team. The closest parent is the first location. Applying `parent()` twice should recover the original team key.

## Modeling | Separate identity from history

A player can register again. Reusing the player's key as the registration key would tie the two lifetimes together. An appearance under a match has a third lifetime. It records the shirt worn at that match.

| Fact | Place to look |
| --- | --- |
| Who is the player? | The player PItem reached by reference |
| Who is registered this season? | Children of the full season key |
| What shirt was worn in match m42? | The value saved on the appearance |

When Harbor corrects shirt 7 to 17, the match still records 7. Fetching today's registration to display yesterday's shirt would change the historical answer without editing the match.

> Agent brief | Trace the reference from match m42, appearance zero to a registration and then a player. Show the parent keys at each step. Mark every field that must stay unchanged after a shirt correction.

Use the full Item key as evidence. Matching shirt numbers offer very little information about identity.

## Modeling | Validate before storing

Run the full correction from `examples/rust`. The program constructs a `StoreCodec` from the Cup schema and the namespace `practice`. It parses the supplied records and validates a snapshot before seeding the stores.

```sh
cargo run --quiet --locked --bin guarded
```

```output
Harbor 17 | Summit 7 | match 7 | stale edit refused
```

The helper that builds a candidate copies the original Item data and replaces two values. That preserves the reference to the player. This controlled fixture uses a fixed time so readers can reproduce the exact comparison.

{{original-corrected}}

`Item::new` checks the Item structure. The Cup model adds a separate rule limiting shirt numbers to 1 through 99. The final check in the program builds a structurally valid candidate with shirt 100 and expects `codec.pack` to reject it.

## Modeling | Test both sides of the change

The same generic exercise runs first on the memory store, then inside SQLite transactions. Its first job is to prove that the two records selected by the program are genuinely different.

{{original-observe}}

Both rows have a shirt value of 7. A check of the shirt alone would allow the test to pass even if both reads returned a copy of one registration. The player references distinguish the two rows before any write.

> Prompt for review | Replace the second team name with the first only in a disposable test copy. Find the earliest assertion that fails. Now restore the names and consider a store that ignores the grandparent. Which observation catches that fault?

Read `exercise` from the start. The direct comparison of keys protects the fixture setup. The comparison of the returned references checks what the store resolved.

## Modeling | Keep each list within a season

The `Collection` trait supports listing direct children. The first argument selects the kind. The second supplies the parent. The final two arguments specify page size and offset. This is the call made by the exercise.

```text
store.children("registration", Some(&home), 4, 0)?
```

Passing `None` asks for primary records of the specified kind. To list a season's registrations, the client needs that precise season. A filter over a page of both teams can leave gaps or imply the wrong total even when the displayed names look plausible.

### A stronger test

Request two records at a time from an unchanged fixture. Collect their complete keys. Compare their order and membership with the single page of four. Repeat under Summit. Assert that no key appears on both lists.

The contract orders keys by token. If the display needs a ranking by player name, specify how the entire eligible result is sorted before applying the page boundary.

## Concurrency | Make two valid proposals

Start with one snapshot called `before`. Two callers prepare different legal corrections. The codec can accept both changes individually. That alone cannot decide which change should become current.

{{original-compete}}

Only the first comparison uses the current stored value. The second still refers to shirt 7. Returning `Conflict` gives the caller a chance to review the change to 17 before deciding whether 19 is still appropriate.

> Agent brief | Reverse the order of the two replacements in a test. Keep the same expected snapshot in both calls. Assert which Item wins and compare the entire winning value with the stored Item.

Comparing only a timestamp is a weak test here. Both proposals deliberately have the same update time. Complete state distinguishes them even when a clock cannot.

## Concurrency | See the SQL condition

The SQLite adapter stores a key token, kind, parent token and full body. In a replacement it decodes the saved body for comparison with the expected Item. It then supplies the exact stored text to a conditional update. This is the shape of that statement.

```sql
UPDATE fjell_items
SET body = ?
WHERE token = ? AND kt = ?
  AND owner = ? AND body = ?
```

The logical comparison accepts equivalent encodings of the same Item. The text predicate catches a change between the read and the update. If the row no longer matches, zero rows change and the adapter returns a conflict.

> Ask the agent | Find the original function and the affected-row check in the pinned SQL source. Why would comparing only the key in the update lose a concurrent edit?

A change followed by an exact restoration of the prior value can evade value comparison. Use an independent revision when every intervening change matters.

## Concurrency | Coordinate two connections

A sequential test fixes the winner. A race test permits either winner and rejects a pair of successes. The test in `guarded.rs` opens two connections to a temporary database file and prepares both proposals before starting the writes.

{{original-racing}}

The two workers wait on the same barrier. Each owns its connection and its proposed Item. A successful replacement yields a candidate winner. Only an explicit conflict counts as the expected loss.

```sh
cargo test --locked --bin guarded two_connections
```

The busy timeout allows time for a competing SQLite write. A driver error still fails the test. Counting any error as a conflict would allow a broken connection to masquerade as correct concurrency control.

## Concurrency | Reopen after both writers

Joining a worker makes its return value available to the test. It does not establish what a new client will read. The race test counts successful results, waits for both workers to finish and opens a new connection to the temporary file.

@ Join / One winner > Reopen / Fresh handle > Compare / Every row

The expected dataset comes from the original fixture with one substitution. Every untouched row must still match its old value. In particular, Summit's registration and the match appearance remain at 7. The winning proposal determines whether Harbor now shows 17 or 19.

> Review prompt | Point to the assertion that fails if both writes succeed. Point to another that fails if the losing value is stored. What failure could escape a test that inspected only the return values?

This checks visibility after reopening the database. Evidence about power loss, filesystem durability and recovery after a process crash needs a different experiment.


## Transfer | Define a verified copy

Moving a record between storage media raises a question about ownership. Is the destination a replica, a temporary cache or the new authority? Begin with a copy. Both stores keep their records. Later steps can decide whether to switch reads.

```sh
cargo run --quiet --locked --bin transfer
```

```output
Drift rolled back, retry matched, divergence refused
```

In this edition `fjell_core::copy_verified` takes a mutable reader, a mutable destination store and a borrowed key. It reads the source, checks identity, attempts to create a destination Item and compares the records read back from both sides.

> Agent brief | Read copy_verified and list the conditions under which it can return true, false or an error. Mark the first line that can change destination state. Which later comparisons might fail?

Use authoritative reads for both sides. A stale cache can report a stable value after a change and defeat the purpose of the second read.

## Transfer | Make a moving source repeatable

A source can change between two reads. Sleeping for a few milliseconds makes a poor regression test. Supply a reader whose answer depends on the read count. In `transfer.rs` the first row holds 1250 cents and the later one holds 1300.

{{rs-drift}}

The two responses have the same key. Returning a different key would exercise a different guard. The fixture increments the count before selecting the answer so the first response comes from `first`.

This technique isolates a precise interleaving while avoiding a timing dependency. Keep the separate two-connection test for actual driver scheduling.

## Transfer | Inspect a failed destination

Start a transaction on an empty SQLite destination. Lend it to the adapter for the duration of the copy. The source changes during the second read. Observe what has happened inside the transaction before rolling back.

{{rs-unwind}}

The conflict reaches the caller after the first version has already been inserted. The caller still controls the transaction. Checking for absence through the original connection after rollback proves the partial copy no longer appears.

> Claude Code prompt | Locate the last use of staged before rollback consumes the transaction. Predict the compiler diagnostic if I use staged again afterward. Explain which borrow prevents that edit.

For a destination without transactions, record the affected key and observed versions for reconciliation. A blind delete could remove a different writer's later work.

## Transfer | Distinguish retries from edits

Now use a stable source. Explicitly copy the account and then its entry to a new destination transaction. A call for the entry alone would leave the account uncopied. Containment identifies a relationship. The application chooses the transfer set.

{{rs-transfer}}

The first result for each key is true. The immediate retry returns false because an identical record already exists. An existing row with a different amount would fail the comparison.

### Try a conflicting replay

The last part of the program changes the source to 1300 and repeats the copy. The new source value survives. The destination keeps 1250. If an agent proposes overwriting it, ask which policy established that the source still wins after two systems diverge.

## Transfer | Plan a collection cutover

A collection copy can pass every per-key check while producing a combination that never existed together. Suppose one transaction moves 50 cents between two entries. If a copier reads the debit before that transaction and the credit afterward, the sum can grow.

| Boundary | Evidence to retain |
| --- | --- |
| Before | Source snapshot ID, complete keys and total cents |
| During | Successful creates, identical replays and conflicts |
| After | Key comparison, total and reference checks at one boundary |

Arrange a stable snapshot or pause writes for the exercise. Include parents and required references, then verify that every original key resolves to the expected full value. Compare the aggregate as a second check. Matching totals alone would miss a swap of owners.

> Agent brief | Sketch how to keep reads on the original source until verification succeeds. Include a stop condition for unexpected destination rows and a procedure for resuming after interruption.

## Transfer | Adapt to another medium

The filesystem adapter in `fjellgrunn/rust-lib-fs` derives a sharded file path from the full key token. A local registration number alone would put two teams in the same file. The record body still carries the full key so a reader can check it against the requested identity.

@ Full key / Both parents > Adapter / Local path > File / Full Item

The adapter assumes a trusted local directory and cooperating writers. An object store exposes a different concurrency mechanism. Check the documented generation or version condition before promising conditional replacement there.

> Agent brief | Compare the file and object storage guides. Choose one disposable location and specify tests for duplicate create, stale replace and readback under two different parents. Identify which test needs a real service.

This book exercises the SQLite destination. Treat filesystem and object storage as separate adapter evaluations. A passing SQL test cannot establish their durability or permission behavior.

## PostgreSQL | Choose the right representation

PostgreSQL can hold Fjell Items in the adapter's own table. It can also host an application with existing account, statement and entry tables. These designs have different integration costs.

| Starting point | First implementation step |
| --- | --- |
| New isolated Item collection | Read the adapter's table and index definitions. |
| Existing normalized schema | Map keys to primary and foreign key columns. |
| Existing read-only report | Project explicit fields from a view and test scope. |

The pinned `PostgresStore` uses a table named `fjell_items`. Each row carries token, kind, owner and body. Its membership index helps find direct children. Initializing that structure will not teach a driver how to join pre-existing business tables.

> Prompt for a design review | Given a synthetic table definition, show the unique constraint that separates entry zero under two owners. Where do event times and references round-trip? List fields that cannot yet be reconstructed.

## PostgreSQL | Borrow the transaction

Enable the `postgres` feature in a separate integration project. The SQL crate's `PostgresStore` takes a mutable reference to a client implementing `postgres::GenericClient`. A transaction qualifies. Make its lifetime visible in the calling function.

```text
Acquire one client
  Begin a transaction
    Borrow it for a store
    Read, validate and replace
  End the borrow and commit
Read again through a fresh client
```

If a second helper obtains another connection from a pool, its work can fall outside the transaction. Ask the agent to trace the handle all the way to each write. Add a deliberate failure between two changes and confirm that neither becomes visible.

Use a disposable database and isolated schema for these checks. Record the server version and isolation level. Repeat the conflict test and inspect the driver error on a serialization failure. A different engine can reject the transaction earlier than SQLite does.

## Service | Run a real application

The companion project `fjellgrunn/example-rust-react` connects a Rust service and a React statement view to PostgreSQL. Use a fresh directory with Docker Compose v2, Git, Node.js 24 and the Rust toolchain. These commands start a local database and serve synthetic data.

```sh
git clone https://github.com/fjellgrunn/example-rust-react
cd example-rust-react
git rev-parse HEAD
docker compose up -d --wait
npm --prefix web ci
npm --prefix web run build
cargo run --locked
```

Open `http://127.0.0.1:4317/`. Record the checkout revision with your observations. The hosted browser preview uses an in-memory fixture, so use the local stack for a persistence test.

Stop the server with Ctrl+C and run `docker compose down` when finished. The volume keeps your data between sessions. On a subsequent run read the current revision before interpreting an edit.

## Service | Trace a REST read

Leave the local application running. In another terminal, use the demo header and address one entry by its account, statement month and local number. The service binds a fixed demo principal to account `acct-7`.

```sh
root=http://127.0.0.1:4317/api/accounts
path=acct-7/statements/2026-11/entries/0
curl -fsS -H 'X-Fjell-Demo: ledger' "$root/$path"
```

Look for a numeric primary key of zero, a statement location and an account location. The amount is −1250 minor units. This ledger records a purchase with a sign. The simpler fixture used earlier recorded a positive amount.

> Agent prompt | Trace the request from src/api.rs through src/data.rs to src/projection.rs. Identify the check for the account, the conversion of the entry number and the fields admitted to the public response.

The demo header is a local guard. A deployed API needs a verified identity and a policy derived from it.


## Service | Read the GraphQL projection

Inspect `docs/schema.graphql` in the companion project. This selection requests just enough data to compare the ledger rows with a REST response. Send it as the query field in the JSON request shown in `docs/interfaces.md`.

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

A merchant may be absent. The service decides whether it can follow that reference. Asking for a nested field does not confer permission to see its target.

### Check your comparison

Find entry zero by complete key. Compare the amount, category and revision at an unchanged database state. Check for GraphQL errors first. A successful HTTP exchange alone can contain a failed operation. Use the server schema to explain why an internal memo is outside this selection.

## Service | Make two editors disagree

Open the same local statement in two browser tabs. Read entry zero in each and confirm their revisions agree. Select REST in one and GraphQL in the other before making either edit. Keep the second form open with its original revision.

| Action | Expected observation |
| --- | --- |
| Save a new category through REST | The saved revision advances by one. |
| Submit a different category with the old revision | GraphQL returns the code `CONFLICT`. |
| Read again through either API | The REST category survives and the amount is unchanged. |

Use the sample requests in `docs/interfaces.md` to supply an explicit old revision if the UI has already refreshed. Reverse the transports and expect HTTP 409 for a stale REST edit.

> Agent brief | In the React view, locate the code deciding when to refresh a stale form. Propose a test that keeps the user's unsaved choice visible without presenting it as committed data.

## Service | Bound the cost of traversal

The companion statement projection uses four scoped reads for account, statement, entries and a small public merchant directory. Two purchases can point to the same merchant. A resolver that fetches the merchant independently for each row would make read cost grow with the number of purchases.

@ Statement / One scope > Entries / Shared merchants > View / Selected fields

Loading a whole directory makes sense only while that directory is small and visible to the caller. If merchants become private, deduplicate the authorized reference keys and fetch them in bounded groups. Keep each permission decision visible in the test.

> Prompt for a performance test | Count store calls while doubling the entry count and keeping the merchant set fixed. Then vary the number of distinct merchants. Record rows read as well as query count. Compare the projected JSON with the prior response.

A single query that returns a large unused directory can still be too expensive.

## Runtime | Respect the blocking boundary

The sample uses a synchronous PostgreSQL client from asynchronous handlers. Follow the `run` method in `src/data.rs`. It obtains a permit before entering `spawn_blocking`. The task owns that permit while it connects, runs the operation and finishes the transaction.

| Resource | What limits it |
| --- | --- |
| Concurrent blocking work | The available permits |
| Waiting for a database lock | A local lock timeout |
| Running an SQL statement | A local statement timeout |

The sample uses repeatable read. A caller who disconnects cannot infer that a running blocking task also stopped. An edit may commit after a browser abandons the request.

> Claude Code prompt | Trace who owns the permit, client and transaction when the awaiting task goes away. Create a diagram of the possible outcomes. Propose a way to reconcile the saved revision before repeating the command.

For a real service, budget database connections and shutdown time independently of the request timeout.

## Runtime | Name the compilation target

An agent may see the same roster in a browser and a native binary and assume the database client can run in both places. Divide the program at the first operation that needs an operating system service.

| Work | Where to test |
| --- | --- |
| Validate a key and project a fixture | A portable crate on each supported target |
| Open SQLite or connect to PostgreSQL | A native process with that driver |
| Load a Wasm module and display rows | The browser with the deployed assets |

A host `cargo check` cannot exercise the browser loader. A WebAssembly build alone cannot show whether the server serves the binary from the correct path or whether the JavaScript glue agrees with it.

> Agent brief | Inspect the example's actual target and feature graph. Call the query from a clean browser session. Capture the requested asset paths, response types and visible result. Distinguish a load failure from a valid empty list.

## Review | Compare three implementations

Return to the books checkout and open `examples/rust`. Run the Rust batch through the answer checker used by the other two language editions. This requires Python 3.11 or later. Stop if either command fails.

```sh
cargo run --quiet --locked --bin batch > answer.json
python3 ../check_answer.py answer.json
```

The checker validates twelve positions across the two grants and the zero-value case. A JSON Boolean, a string containing digits or an unexpected property fails the check. An extra internal field is a public contract change even when every displayed amount is correct.

### State the limit of that evidence

The same JSON can come from a constant, an unauthorized fetch followed by filtering or a correctly scoped lookup. Pair the black-box result with the read observations from `batch.rs`. Ask for that second kind of evidence in any translation of the code to another language.

Delete the generated answer file after the exercise.

## Review | Ask for a reproducible handoff

An assistant can leave useful evidence for a second agent without exporting the whole chat. Preserve the command, fixture revision, observed output and what remains uncertain. From `examples/rust` run these checks after reviewing the proposed patch.

```sh
cargo fmt --check
cargo clippy --locked --all-targets -- -D warnings
cargo test --locked
cargo run --quiet --locked --bin guarded
cargo run --quiet --locked --bin transfer
```

The local tests exercise synthetic inputs, including real SQLite connections. They do not start the companion server. Keep separate evidence for the HTTP request, the GraphQL response and any check of the React view.

> Fresh chat prompt | Review the attached patch without reading the previous agent's conclusions. Identify the strongest untested claim about storage or permission. Cite one line of code and design a failing example. Report only commands you actually ran and call out skipped services.

A good handoff lets the next reviewer challenge a specific claim in minutes.

## Exercise | Stop at the first failed read

Finish the earlier exercise on partial failure. A request for A/0 succeeds with zero. B/0 must be denied without a read. A/1 encounters a backend failure. A/2 would be valid but must never run. Give the agent the existing `batch` signature and these inputs.

```json
[["A", 0], ["B", 0], ["A", 1], ["A", 2]]
```

> Paste into Claude Code or ChatGPT | Write one regression test for grant A. Use a closure that records full keys and fails on its second call. Keep production code unchanged. Demonstrate that a caller cannot receive a partial success. Explain how the test would catch both a forbidden read and an accidental retry.

Predict the keys that should reach the closure before running the answer on the next page. In particular, identify which request occupies position two in the call log. The position of a request in the original list can differ from its position among authorized reads.

## Worked answer | Check the error and the trace

The test `stops_at_failure` in `src/bin/batch.rs` injects a failure on the second actual read. It uses a recognizable test error to prove that `batch` preserves the original reason.

{{rs-short}}

The binding `a` below holds the key for account A. Compare the entire call log including order.

{{rs-check}}

Run `cargo test --locked --bin batch stops_at_failure`. A retry would add another call. Reading before checking permission would put B in the trace. Both mistakes can leave the returned error looking correct.
