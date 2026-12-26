## Introduction | Database records and Item keys

Fjell defines a record model for applications that read and write databases, document stores or files. An Item contains a typed key, event times and application fields. Use a `PItem` for independent identity and a `CItem` when the record's identity includes a parent path.

Call the chosen adapter with the complete key. For example, the Python memory store reads with `MemoryStore.get(key)`. This volume starts with the equivalent SQLite mapping. Bind the account ID and entry ID in `SELECT`, then decode the JSON Item. The SQLite code uses `sqlite3` directly and requires no Fjell package.

The database enforces physical uniqueness and owns committed state. The adapter translates keys and operations. The application supplies authorization, conflict policy and the fields returned by each view.

## First read | Primary and contained Items

A `PItem` key contains a kind and a primary ID. A `CItem` key adds the ordered parent locations required to identify the record. A reference to another Item may be stored as a field without becoming part of the containing record's key.

### Worked example

Account A is a `PItem` of kind `account`. Its entry 0 is a `CItem` of kind `entry`. The same local entry ID is valid in B.

| Account | Entry | Cents |
| --- | --- | --- |
| A | 0 | 1250 |
| B | 0 | 900 |

Lookup by `0` alone matches both records. Lookup by the complete key for A returns 1250 cents. Event times and the amount are Item data and are not part of the key.

## Structure | Key fields and parent order

The portable entry key serializes the record kind as `kt`, the local ID as `pk` and the ordered parent array as `loc`. Each parent supplies its kind and its location ID `lk`.

```json
{
  "kt": "entry",
  "pk": 0,
  "loc": [{"kt": "account", "lk": "A"}]
}
```

| Field | Meaning |
| --- | --- |
| kt | The kind of record |
| pk | The record's ID within its parent |
| loc | The parents, starting with the nearest |
| lk | A parent's ID |

Match both the type and value of each ID. Numeric `0` differs from text `"0"`. If the parent is a statement within an account, list the statement before the account. A separate merchant reference belongs in the payload.

## Storage | Map the Item key to SQL

Use a composite primary key for the account ID and the entry ID. The listing uses a SQLite `STRICT` table and stores the full JSON document in `body`.

{{sql-create}}

{{sql-save}}

Derive the columns and body from the same validated Item. This table implies the record kind and accepts one text parent ID and one integer entry ID. A shared table needs an explicit kind discriminator and a mapping for each supported key shape.

## Retrieval | Bind the complete SQL key

Bind account and entry as separate parameters. The question marks are SQLite placeholders. This query reads the body for exactly one physical key.

{{sql-select}}

{{sql-count}}

The second query omits the parent and counts two matches. The program also compares the decoded Item including event times, verifies the value for B and checks that A/1 is absent. An SQL execution error is outside the missing-row case.

## Operations | Store operations and authorization

Translate a caller's intent into an operation with the required return and failure behavior. Enforce constraints at the write boundary, where the database can arbitrate concurrent requests.

| Operation | Result to require |
| --- | --- |
| Create | Save A/0 once. A second create leaves the first value intact. |
| Read | Return A/0 for A. Report an absent A/1 separately from a failed request. |
| Update | Change 1250 to 1300 only if the stored version still matches the one you read. |
| Delete | Remove the expected A/0. Keep B/0 intact. |

! overview | Two routes across a river and a bridge | Compare the decoded payload under each full key after a copy. Matching row counts do not detect exchanged values.

> Access check | Resolve allowed scope before reading the store or cache. Invalidate affected views after a committed change.

## Exercise | Run the SQLite mapping

Use Python 3.11 or later with SQLite 3.37 or later. The program uses a fresh in-memory database and no third-party package.

```sh
git clone -b v0.4.0 https://github.com/fjellgrunn/books
cd books
python3 examples/python/tables.py
```

### Expected output

```output
A 1250
B 900
duplicate rejected
```

The duplicate insert raises a constraint error. The check reads both original amounts from the database after the failed write. This program establishes the mapping and tests no remote adapter behavior.

## Identity | Keys, revisions and projections

Compare logical identity with the full key. Compare write versions with the version or precondition defined by the authoritative store. Compare projected fields to tell whether a particular view changed.

A correction to a private memo can change the stored revision without changing the key or the amount in a public response. A projection comparison cannot verify a write to a field it omits.

> Exercise | Change only a private field in synthetic data. Verify the stored revision and exact public response independently.

## Identity | Independent records

Use a primary Item when the ID remains valid across changes in related records. Select a stable ID issued within a documented uniqueness scope. A display label can change and may be shared by several records.

### Worked example

The roster fixture models a player independently of the player's memberships. A release from one team leaves this key valid.

```json
{"kt": "player", "pk": "p8"}
```

The example treats the league as independently identifiable too. The database must enforce the chosen ID scope. An ID issued by one club need not identify the same person elsewhere.

## Identity | Contained relationship records

Use a contained Item when a local ID is allocated within its parent. Put relationship attributes on that record. Keep the target's own key as a reference so multiple contained Items can point to it.

### Worked example

The roster stores each membership under a team. Each membership keeps its own jersey and references the independently keyed player.

| Team | Member ID | Player and jersey |
| --- | --- | --- |
| A | 0 | p8 wears 12 |
| B | 0 | p8 wears 31 |
| B | 1 | p9 wears 12 |

Deleting A/0 must leave B/0 and the player intact. Compare both full keys after deleting one membership.

## Identity | Ordered parent paths

A parent may itself be contained. A complete key lists every parent location from nearest to farthest. Construct the path at the application boundary and validate the complete sequence before lookup.

### Worked example

The membership key includes team, season and league. A team ID can recur in a different season.

{{roster-address}}

The fixture decoder rejects a reversed array. Reordering object fields has different semantics from reordering `loc` elements.

## Identity | Changes to key fields

A change to any key field addresses a different Item. If a move requires closing the original and creating or reusing the destination, define both outcomes in the write policy. Use an atomic operation when partial moves are invalid.

### Worked example

In the roster, a move from A to B preserves p8's player reference. B/0 already exists. Decide whether to reuse it or reject the move. If the application requires one active team per player and season, enforce that rule across teams. A per-team key cannot enforce it.

## Identity | Containment and reference indexes

A containment key supports lookup by parent. A separate reference can support the reverse query when the store has an index on that reference. Resolving the target may require another authorized read.

### Worked example

Find members of B by parent scope. Find every membership for p8 through an index on the player reference. Resolve the display name using the permitted player view. The membership remains the source for its jersey.

A SQL secondary index can serve the reverse query. A separately maintained document index needs a repair procedure and a documented delay after writes.

## Mapping | Composite keys and foreign keys

Use a composite primary key when multiple columns identify the record. Scope every exact lookup to those columns. Index independent references separately for the queries that use them.

### Worked example

The roster schema uses league, season, team and the local membership number. The same player ID can appear in several rows.

```sql
CREATE TABLE roster (
  league TEXT NOT NULL,
  season INTEGER NOT NULL,
  team TEXT NOT NULL,
  number INTEGER NOT NULL,
  player TEXT NOT NULL,
  jersey INTEGER NOT NULL,
  PRIMARY KEY (league, season, team, number)
)
```

This isolated table has no parent or player foreign keys. In a complete schema, reference the appropriate parent and player tables and test the deletion policy before enabling cascades.

## Mapping | Embedded and separate documents

Embed contained records only when their size and write frequency fit the parent's limits. One read can return an embedded collection. Concurrent changes to different elements may still contend on one document or revision.

Storing one document per contained record allows independent writes. Listing them requires a parent-scoped query, a stable order and a rule for records whose parent has been removed.

Persist the same stable local ID in either representation. Locate an embedded record by this ID rather than its array position.

## Mapping | Validate ID types during conversion

SQL columns have declared types. JSON preserves types and HTTP path components arrive as text. Validate the decoded value before converting it to a storage key.

```json
[0, "0", false, null]
```

The integer-key fixture accepts only the first value. A Python Boolean is an instance of `int`, so check its exact type before accepting it. Keep `0` when testing for absence.

The portable range used here is zero through 9,007,199,254,740,991. For larger integers, agree on a representation before passing the value to JavaScript. Precision already lost in a number cannot be recovered by serializing it as text.

## Mapping | Compare structured keys locally

A local map can index a deterministic serialization of a validated key. Sort object fields if required by that local encoding. Preserve scalar types and the order of every array.

{{roster-token}}

The Python helper distinguishes numeric and text IDs and retains the ordering of `loc`. It does not define a cross-language byte encoding. Use the selected adapter's documented encoding for filenames or database columns and test its collision handling separately.

## Worked example | Round-trip SQL and JSON records

Verify conversion by reading a serialized export independently and comparing its records to the source under full keys. This program uses SQLite `STRICT` types and one JSON object per output line.

```sh
python3 examples/roster.py
```

```output
3 memberships, 2 players
duplicate, missing, swapped and malformed rejected
A/0 12, B/0 31, unauthorized read denied
```

The fixture has three memberships referencing two players. The verifier checks the fixed event fields and rejects unexpected fields. It is not a general live-record decoder.

> Exercise | Change one exported value before the independent read. Identify the comparison that rejects it.

## Mapping | Detect swaps and duplicates

Compare complete payloads by complete key. Swapping two field values preserves counts and their total. The verifier checks the association between each key and its payload.

{{roster-compare}}

Indexing can collapse duplicates. Compare the map size with the input size before comparing it with the expected map. Input order does not matter for this test. If a contract requires a ranked response, compare an ordered result or verify persisted ranks.

## Storage choices | Write and read authority

Specify which store accepts a correction and which stores only serve derived copies. A PostgreSQL transaction can commit the authoritative state. An export answers questions about a fixed snapshot. A browser response represents an authorized view at a particular fetch time.

For each derived copy, document its refresh trigger, staleness limit and failure behavior. A timer schedules refresh attempts but cannot bound stale reads during an outage unless old state stops being served.

If another writer is introduced, define how both writers coordinate or resolve conflicts before accepting writes from both.

## Storage choices | Enforce create-only semantics

Require the absence condition where the write is decided. A read followed by an unconditional save allows two callers to observe absence and both attempt a write.

| Medium | Candidate enforcement |
| --- | --- |
| Relational | Insert under a complete unique key. |
| Document | Use the driver's create-only primitive. |
| Filesystem | Claim the path with exclusive creation on a supported filesystem. |
| Object store | Require an absent object generation on the write. |

Use the chosen backend's supported primitive. Exclusive file creation can prevent a duplicate name without guaranteeing complete content after a crash. Test the visibility of partial content and verify recovery separately from uniqueness.

## Storage choices | Reconcile ambiguous commits

Distinguish a verified failure before commit from a lost response after a possible commit. A duplicate on retry proves the address is occupied but does not identify which request took effect.

@ Request / Create A/0 > Store / Commit > Network / Reply lost

Persist an operation identifier and sufficient information to compare the requested operation. Where possible, commit the operation record and state change together. Return a prior result only after rechecking access. A repeated identifier with different input is a conflict.

> Exercise | Drop the first response after commit. Verify the stored value and confirm retry does not produce another notification.

## Storage choices | Guard updates by revision

Use a precondition evaluated by the authority when a stale write must fail. This SQL sketch targets a separate schema containing a revision column. Bind values in production code.

```sql
UPDATE membership_revision
SET jersey = 14, revision = revision + 1
WHERE league = 'L' AND season = 2026
  AND team = 'A' AND number = 0
  AND revision = 7
```

One affected row indicates a successful conditional update. Zero rows can mean stale revision, missing record or a failed scope condition. Recheck through an authorized read if policy permits distinguishing them. Wall-clock timestamps alone may not provide a unique or ordered revision.

## Storage choices | Deletion and retained history

Define deletion independently for authoritative state, active queries and retained history. A hard delete removes the row. A soft delete requires every active query to filter the marker. A separate history may retain a limited view of prior state.

Test a current read, an authorized history read and an older import after deletion. Prevent delayed changes from reintroducing a removed Item. If deletion markers expire, document when replay is safe and how to reconcile older input.

> Optional agent exercise | Propose a test that replays a stale update after deletion. Verify the Item is still absent without disclosing its history to a denied caller.

## Reading data | Authorize cache hits

Apply current access checks before reading a cached value. This helper receives a precomputed set of allowed teams and serves the roster fixture's one integer field.

{{roster-view}}

The demonstration has no freshness policy. For application views, partition by full key and the relevant projection and access scope. Check revocation before reuse. Prevent old in-flight requests from filling a replacement session after logout.

## Reading data | Invalidate dependent reads

A committed update can change the detail response, filtered lists, sorted pages and aggregate results. Identify every cached query that depends on the changed fields.

A collection revision can separate old pages from new ones. Cache a page under the revision it read and let old generations expire. Invalidation may reduce hits for unchanged pages within that collection.

> Ordering check | Pause a list read, commit a change, publish the new revision and release the old read. Verify it cannot fill a slot for the new revision.

## Reading data | Order paginated results

Use a total order within the query scope and include all ordering fields in the cursor. A predicate on the first sort field alone can skip remaining rows with the same value.

### Worked example

For a fixed league and season, order the fixture by jersey, team and membership number.

```text
(12, A, 0)  (12, B, 1)  (31, B, 0)
```

At page size one, the second row must still be a 12. Bind a cursor to its filters and authorized scope. To guarantee a consistent scan while rows change, read a fixed snapshot or document movement and repeat behavior.

## Reading data | Batch referenced records

A query for a page of 50 records followed by one lookup per reference can issue 51 store calls. Collect distinct permitted reference keys and use a bounded bulk read if the adapter supports it. Reassemble in the original record order.

### Worked example

@ Memberships / A/0, B/0, B/1 > Players / p8, p9 > Results / p8, p8, p9

Test a repeated reference and a missing or denied reference in the middle. Verify the unavailable result stays associated with its original position. Measure the calls between the application and store.

## Reading data | Project allowed response fields

Build the response from an explicit allowlist. Check authorized scope before fetching protected data. A projection that removes known private fields can expose a new field added to the stored schema.

### Worked example

A public roster view may return just this field. The associated player reference need not be exposed.

```json
{"jersey": 12}
```

Apply the same visibility rule in REST and GraphQL. Add a synthetic private field and compare exact response and client cache fields, including error cases.

## Reading data | Classify read failures

Keep absence, denial, unavailability and invalid stored data distinct inside the application. The public API can intentionally map absence and denial to the same response when disclosure rules require it.

| Internal outcome | Example decision |
| --- | --- |
| Absent | Display an empty slot. |
| Denied | Clear prior content. Apply the public disclosure policy. |
| Unavailable | Offer a bounded retry and label any permitted stale view. |
| Invalid data | Stop the conversion and record a safe diagnostic. |

Test the same requested key under each condition. A timeout must not become a persistent negative cache entry. Log stable error categories and a correlation ID without recording private payloads.

## Components | Select by operation and evidence

Start with the guarantees the caller needs. A database constraint alone can enforce uniqueness on one physical table. Add portable keys and codecs when another implementation must preserve the logical identity.

| Requirement | First place to look |
| --- | --- |
| Agree on the full address | Types and the portable Item profile |
| Reject an invalid document | Validation plus your domain rules |
| Translate data between stores | Bridge, codecs and the actual storage adapters |
| Guard an operation | Library policy or an application service with explicit access checks |
| Compare the business result | Contracts and conformance fixtures |

Check validation, policy and adapter behavior independently. A valid Item can still be unauthorized, and a supported method can still have different failure behavior in a different database.

## Components | Find a versioned API declaration

Identify the installed package and resolve the matching public declaration before calling a symbol. Read a direct integration test for an example of valid arguments and error handling.

| File | What to take from it |
| --- | --- |
| `AGENTS.md` | Purpose, first check and where to stop |
| `FJELL_AGENT.json` | Exact package context, boundaries, evidence and related IDs |
| `agent/api.md` | Named symbols and pointers to declarations and tests |
| `agent/use.md` | Integration choices and a prompt to adapt |
| `agent/verify.md` | Prerequisites and proposed checks |
| `agent/SKILL.md` | A task sequence for a coding tool |

Older distributions may not ship the guide files. Use a companion guide only when its version and source references match the relevant API. Runtime exports and behavior still need verification in the selected environment.

## Components | Package and evidence revisions

Read the distribution version and the evidence revision independently. A documentation release can describe one package and cite a different source revision. Neither field proves which code the application has loaded.

```text
distribution.version       package under review
evidence.referenceVersion   version of the example
evidence.revision           exact source commit
evidence.path               example or test file
```

Inspect the assertion at the cited source revision. A duplicate-write test against a memory store cannot establish how a remote database arbitrates independent writers. Reproduce the precondition and relevant failure with the deployed adapter version.

## Components | Verify the resolved package

Use the lockfile and loaded package to identify the implementation. Equivalent Item field names do not imply identical exports, error categories, features or operational guarantees.

| Stack | Ask for this evidence |
| --- | --- |
| TypeScript | Installed npm version, public exports and a checked runtime input |
| Python | Selected interpreter, distribution metadata and source pin where applicable |
| Rust | Cargo package source, active features, compiler and locked revision |

Compare parsed values and error meaning when data crosses implementations. Use byte equality only under an explicit encoding contract. A source preview and a published package require different installation and support assumptions.

## Components | Record a reproducible adapter case

Provide the complete key, input shape, relevant operation and expected error category when documenting an adapter issue. Include the package revision, backend version and output of the exact command. Use synthetic data that exercises the same boundary.

> Optional agent exercise | Supply only the key definition, operation and two observed outcomes. Ask the agent to identify which assertion detects an omitted parent and to list any missing source.

## Components | Query local component guides

In a trusted checkout of `fjellgrunn/agent-guides`, use Python 3.11 or later. `list` filters entries by language and query. `read` selects a named section. `prompt` emits text for an optional coding exercise.

```sh
python3 guide.py list --language python --query item
python3 guide.py read python-types --section api
python3 guide.py prompt python-types
```

The guide reader does not verify installed code. A local MCP client can call `find_fjell` and `read_fjell` for the same source guidance. These tools do not perform writes or migrations.

## Verification | Test each parent dimension

A passing fixture cannot verify a key component that never varies. Add records with the same local ID and nearest parent but different outer parents. Verify the lookup succeeds independently for both addresses.

The roster regression can reuse a team ID and season in two leagues. In a disposable copy, omit the league from the index to verify that the test detects the collision. Restore the complete key and rerun the same check.

## Verification | Test ID collisions and denial

Test two records with identical local IDs under different parents. Read each record from the store after both writes. Check a denied request and repeat the allowed request to detect shared cached data.

### Worked example

| Step | Action | Result to check |
| --- | --- | --- |
| 1 | Save A/0 | 12 persists |
| 2 | Save B/0 | 31 persists |
| 3 | Read A/0 again | Still 12 |
| 4 | Read B/0 as A only | Denied |
| 5 | Read allowed B/0 | Still 31 |

Reverse insertion order and repeat the sequence. This detects indexes that silently retain either the first or last duplicate local ID. An assertion on a local copy of an input does not exercise the reader.

## Verification | Measure concurrent writes

A concurrency result should specify the adapter, driver, version and transaction setup. Release two independent writers against the same valid key and record their outcomes. Verify committed state independently after both return.

A controlled mock tests how the caller maps an error. It cannot decide what a database does across separate connections. Keep predicted outcomes separate from results obtained with the real backend.

## Verification | Locate the source of a conflict

Verify which boundary rejected a duplicate operation. An application validator, adapter primitive and database constraint can report similar failures. A malformed second request proves nothing about conflict handling for valid data.

Create one record, then submit a second valid create with the same key and different payload. Record the error category, read the original from the authority and inspect side effects. Include version and transaction scope with the result.

## Migration | Validate a fixed export

Decide which source snapshot the export represents. A long scan without snapshot isolation may contain old and new revisions. Start with a bounded synthetic export and an empty disposable destination.

@ Source / Fixed export > Stage / Validate keys > Compare / Read back

Record one disposition per input. Keep safe diagnostics for duplicates, malformed IDs and unknown parent kinds. Read back accepted records and compare full key and payload. Confirm that rejected records never reached the destination.

## Migration | Resume committed batches safely

A checkpoint can lag a committed batch. Replaying it must not overwrite a more recent destination change. Classify existing data using a stable source identifier and comparable revisions. Unrelated wall clocks do not provide comparable revision numbers.

| Existing destination | Possible action |
| --- | --- |
| Same source revision and same content | Record an already completed import. |
| Newer destination revision | Preserve it and report a conflict. |
| Same revision and different content | Stop that key for investigation. |

Force interruption just after commit and before checkpoint. Compare a clean run and a resumed run, including operation records and externally visible events.

## Migration | Compare projected results

Conversion tests compare records. Query tests verify scope, filters, ordering and projection. A store may distinguish absent fields from explicit null, which can change the active-record set even when the underlying values moved correctly.

For the roster fixture, compare exact permitted player IDs, both memberships with jersey 12 and the ordered second page. Include absent and denied reads. Determine expected results from the policy and an independently reviewed fixture rather than deriving both sides from the converter.

## Migration | Define a reversible read cutover

Keep the original store authoritative while comparing permitted responses from a disposable destination. Document snapshot position and replication delay before interpreting differences. A read rollback remains viable while the original stays current.

Once the destination accepts exclusive writes, reverting requires capture and reconciliation of those writes. Test the cutover by forcing a failed comparison and confirming the original reader still serves the expected data. Keep operational approval separate from the test.

## Exercise | Project memberships by reference

Build a read-only grouping by player for one league and season. Filter by permitted membership scope before grouping. Preserve each membership and its own jersey while listing each player once.

### Expected fixture result

With both teams allowed, p8 has A/12 and B/31 and p9 has B/12. With A only, p8 has A/12 and p9 is absent. Test shuffled input and an empty season. Do not modify source documents.

## Worked answer | Filter records before grouping

Apply scope and access to each membership before grouping on the independent player reference. Filtering groups after they have been assembled can expose an unauthorized membership alongside an authorized one.

{{roster-solution}}

Run `python3 examples/roster_answer.py` in the checkout. It checks all six input orders, two scopes and an empty season. It also uses another league to verify the filter. The fixture assumes permitted visibility of player IDs. Use an approved identifier for other audiences.
