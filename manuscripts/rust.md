## Problem | Two open forms

Two club officials load the same registration at nine o’clock. One receives a request for shirt seventeen. The other has an older message asking for nineteen. Both forms still show number seven.

! letters | Two people put their letters into a single red letterbox. | Two writers have read the same record. Which observation should a database trust?

Saving one form changes the premise of the other. A plain replacement lets the last save win. We want the second official to see a conflict and an invitation to reread.

We will carry the old Item to the write alongside the proposed Item. A single Rust function will exercise that agreement in memory and in SQLite. A second experiment will give two threads separate connections to a real file. The winner may vary. The number of successful replacements must always be one.

## Problem | Build the exercise

Use Git, Rust 1.89 or newer, Cargo and a C toolchain. The native driver builds its bundled SQLite library. The first run downloads source dependencies and may take a few minutes.

```sh
git clone --branch v0.1.0 --depth 1 \
  https://github.com/fjellgrunn/books.git
cd books/examples/rust
cargo run --locked --bin guarded
cargo test --locked --bin guarded
```

The binary runs the deterministic stale form exercise. The test runs the two-connection race. The program’s receipt should read as follows.

```text
Harbor 17 | Summit 7 | match 7 | stale edit refused
```

The project uses the Rust 2024 edition. Fjell source dependencies are pinned to Git commits, including preview packages. Cargo.lock records the resolved dependency graph. If Cargo asks to update it during this exercise, check the checkout and toolchain before accepting a change.

## Model | Start with a key

The Cup fixture contains 27 related Items. Two teams each have a season called 2026. Each season has a local registration zero. We need keys that preserve both occurrences.

{{season}}

Read this expression from left to right. It starts with a team and derives its season. The question mark returns early on a key error. The final call produces a result that the helper returns to its caller.

@ Start / Team > Derive / Season > Derive / Registration

Next we will call `child` with the integer zero. Do not convert it into text just because the season happens to be text. The key has enough information to distinguish those values.

> Before storage | The program embeds a trusted model and synthetic records with `include_str!`. It asks the codec to validate the complete snapshot before seeding either store. Rebuild if you change the embedded fixtures.

## Model | Choose a trait boundary

{{generic}}

A collection can list direct children. In this version it also implements Store, which in turn implements Reader. That lets the generic exercise call `children`, `get`, `create` and `replace` without knowing anything about a database connection.

The mutable borrow allows the implementation to advance transaction or client state. It grants exclusive access through that Rust reference for the duration of the call. Another process can still reach the same database. The write itself needs a guard.

## Reading | Separate three outcomes

{{observe}}

The return type of `get` is `Result<Option<Item>>`. A missing key is an ordinary possibility. A failed query is another outcome entirely. The exercise propagates the latter with the first question mark, then converts an absent required fixture row into a conflict.

| Result | Meaning for an API |
| --- | --- |
| Ok with a value | Check the record and construct the allowed view. |
| Ok with no value | Apply the service’s absence policy. |
| Error | Classify the failure before deciding whether to retry. |

Both shirts are seven. Comparing player references gives us independent evidence that the lookups reached distinct records.

## Creating | Refuse a stranger

{{duplicate}}

The seeded registration already exists. We submit another Item with the same key and shirt 99. The pattern requires the duplicate variant. An unrelated database error cannot satisfy this test. Rereading the entire original Item guards against an implementation that overwrites the row before reporting a conflict.

The SQLite adapter inserts with a conflict clause on the primary token. An insert that affects no row returns a duplicate. The database arbitrates competing creates.

> Retry after uncertainty | If a connection fails during a create, reread the authorized key and reconcile intent. A duplicate can mean a previous attempt succeeded. It can also mean an entirely different writer got there first.

## Replacing | Build a candidate

{{corrected}}

Cloning the JSON value preserves the entire old record for comparison. We change a single domain field and its update instant. Constructing an Item checks the general record structure. The codec then checks the candidate against the Cup domain.

The example fixes the update instant to one practice date. Both competing proposals use it. A timestamp alone would therefore be an especially poor way to distinguish the proposals.

### Test the upper bound

The domain allows shirts from one through 99. The program can construct a structurally valid Item with shirt 100, then verifies that the codec refuses to pack it. A database that accepts JSON cannot infer that business rule on its own.

## Replacing | Make the loser visible

{{compete}}

The first replacement carries the original observation and the candidate with shirt seventeen. The second carries the same original observation and shirt nineteen. It loses because the stored value has changed.

@ Read / 7 > Save / 17 > Save from 7 / Conflict

Keep the old Item until the replacement finishes. If the user still wants nineteen, present the current team sheet and ask for a fresh decision. An automatic loop that substitutes the latest expectation would turn a guarded edit into a last-writer-wins policy.

## Replacing | Check the neighbors

{{unchanged}}

An edit can look correct while damaging another row. Our second assertion compares Summit’s complete registration with its original value. That catches incorrect selection by the local number alone.

The next pair of assertions answers a historical question. At match m42, appearance zero recorded shirt seven. The reference from the appearance to the registration still resolves to Harbor’s key. The link survives the edit while the appearance keeps the old number.

> A further exercise | Try swapping the two registration keys in your local copy. Which assertion fails first? Ask whether a single test against a single team would have given you the same warning.

## Adapters | Establish a reference

{{memory}}

A memory store makes a useful reference because we can afford to create a fresh one for every test. The code checks the same domain rows, duplicate handling and conditional replacements we expect from the SQL adapter.

The roster query asks for up to four direct children of Harbor’s season. The exercise checks the count and verifies every returned parent. In a larger league, ask for subsequent pages and state how your reader sees a consistent roster across them.

### What the reference cannot prove

An in-memory success tells us little about locks, persistence after restart, transaction isolation or the cost of copying a body to another process. Those properties depend on the medium. Keep the generic exercise small enough to reuse, then test the medium on its own terms.

## Adapters | Open the database

{{sqlite}}

The SQL adapter accepts a borrowed connection. Here the connection belongs to the binary. The program initializes a fresh in-memory database, opens a transaction and seeds all the rows. The explicit commit makes them available to the next transaction.

| Column | Purpose in the adapter |
| --- | --- |
| token | Binary-collated identity and primary key |
| kt | Record kind for collection queries |
| owner | Parent token or the empty primary marker |
| body | Full Item as JSON text |

An index on kind, owner and token supports direct children in token order. Existing normalized tables require their own mapping. Initialize only in an empty, dedicated schema.

## Adapters | Look inside the guard

The SQLite implementation reads the stored body and compares the parsed Item with the caller’s expectation. Equal JSON can have different whitespace. Saving the original text avoids predicting which spelling was written.

The subsequent update checks every address column and the exact body text observed by that read. The shape of the parameterized statement is shown below.

```sql
UPDATE fjell_items SET body = ?
WHERE token = ? AND kt = ? AND owner = ?
  AND body = ?
```

When another writer changes the body between those steps, the old text no longer matches. An update affecting zero rows returns a conflict.

> A limit of value comparison | A value might change and then return to exactly the earlier value before the save. If every intervening edit matters, require a monotonic revision or an append-only history at the authoritative store. A timestamp chosen by a client is insufficient.

## Transactions | Rehearse a rollback

{{rollback}}

Inside the trial transaction the same generic exercise sees seventeen. After the rollback we query through the original connection and require seven. Checking both sides catches a write performed outside the intended transaction.

The store borrows the transaction while the exercise runs. Once the call returns, the owner can consume the transaction with `rollback`. That ownership boundary is a good place to decide what should happen after an application error.

> Beyond the database | Rollback cannot retract an email or a scoreboard update already sent to a browser. Record publication work durably with the committed change, then deliver it through a separately recoverable step.

## Transactions | Commit with evidence

{{commit}}

The second transaction starts with the original fixture because the rehearsal rolled back. The exercise repeats the competing edit, then the transaction owner commits. The next read sees the new shirt outside the transaction.

### What if the answer is lost?

A client can lose its connection while a remote database is acknowledging a commit. Treat that as an uncertain outcome. Record an operation identifier with the change and reconcile it on a fresh connection before repeating any side effects.

The in-memory SQLite example proves the transaction boundary. To ask what a new process could read after a close, we need a file. The companion test creates one in a private temporary directory and opens it from independent connections.

## Concurrency | Release two writers

{{racing}}

The test prepares two SQLite connections, loads the old registration from each and constructs two valid proposals. Each thread owns its connection. An in-process barrier ensures both proposals are ready before either calls `replace`.

Only the expected conflict counts as a lost race. A busy database, an unexpected validation failure or a thread panic fails the test. A ten-second SQLite busy timeout gives the short competing statements room to finish.

@ Two clients / Read 7 > Gate / Both ready > File / One winner

Join both workers. Require exactly one returned Item. Reopen the database and compare every key with the seeded rows, substituting the winner only for Harbor’s registration zero. That final sweep checks persistence and collateral changes together.

## Beyond SQLite | Try the next medium

The Rust SQL repository includes a PostgreSQL implementation behind its own feature. Its store can borrow a client or a transaction. Start with a disposable database and the repository’s integration test instructions. Review the feature selection and database permissions before pointing at any shared environment.

| Preserve | Test again on the target |
| --- | --- |
| Complete identity | Collation, key encoding and owner index |
| Duplicate rejection | Unique constraint and transaction outcome |
| Guarded replacement | Isolation, contention and retry policy |
| Public view | Allowed fields and exact response shape |

A PostgreSQL transaction can have different failure semantics from a SQLite transaction. Classify serialization failures separately from a stale business decision. Retrying a transaction may be appropriate. Replacing the old observation with a newer one requires new intent.

> The handoff | Give the next implementer the fixture, the generic exercise and the independent-client test. Ask for the final Harbor registration, the untouched Summit registration and the historical appearance. Require those answers before comparing performance.
