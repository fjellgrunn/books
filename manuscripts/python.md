## Introduction | Python Items, stores and archives

Fjell for Python represents database records as Items with a typed key, event metadata and application fields. Construct a parent with `Key(kind, id)` from `fjell_types`. Call `parent.child(kind, id)` for a contained record and pass that complete key to `MemoryStore.get` from `fjell_lib`.

`create(item)`, `replace(expected, replacement)` and `remove(expected)` express different write conditions. A memory adapter tests them in one process. The SQLite exercise maps Item keys to real SQL columns. `DuckArchive` captures validated Items under a name and exposes a reader for that fixed set.

Use Git and Python 3.11 through 3.14 in an isolated environment. Start with the pinned first requirements. Later exercises install additional dependencies for projection and DuckDB. They do not require a remote database.

## First read | Run the Python lookup

Use Git and Python 3.11 through 3.14. In an already prepared Quick Start environment, run just the last line from `examples/python`. The program looks up two Items with local ID zero and a third, absent key.

```sh
git clone -b v0.4.0 https://github.com/fjellgrunn/books
cd books/examples/python
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r first.txt
python first.py
```

### Expected output

```output
1250
900
missing
```

{{py-read}}

Both numbers are cents. An absent entry is printed as `missing`.

## Reading | Build a Key and call get

Load the four local Items with `loads` from `fjell_types` and initialize `MemoryStore` with them. These operations do not connect to a database.

{{py-load}}

Call `child` with the record kind and numeric entry ID. Call `get` with the resulting key.

{{py-find}}

The return is an Item or `None`. Test absence with `is None` so a zero amount remains valid. The output string `missing` belongs to the example.

## Creating | Create Items and list children

Run `python edit.py` in the example directory to exercise an initially empty store. `create(item)` requires a free key.

{{py-create}}

{{py-owner}}

Call `children` with the requested kind, full parent and result limit. Apply the application's access rule before listing.

{{py-page}}

## Editing | Build an immutable replacement

Read the original snapshot. Use `to_dict()` to obtain a copy, update the allowed fields and construct an `Item`. Preserve the key and creation event. The fixture uses a fixed update time.

{{py-change}}

Calling `create` with the same key raises `Duplicate`. The assertion reads back the original.

{{py-duplicate}}

The candidate has not been written. Use `replace` with the original snapshot to commit it.

## Conflicts | Replace only the expected snapshot

`replace(expected, replacement)` compares `expected` with current state before saving the replacement. This example first commits 1300, then attempts to write 1250 using the stale snapshot.

{{py-stale}}

@ Read / 1250 > Save / 1300 > Stale save / Conflict

`Conflict` and `Duplicate` are distinct `fjell_core` exceptions. On conflict, reload authorized state and decide whether the change is still valid. Resubmitting with a new precondition can undo the other edit.

## Deletion | Remove only the expected Item

`remove(expected)` requires the current snapshot. The first call with the old version raises `Conflict`. The second call supplies the version saved by `replace`.

{{py-delete}}

### Expected output from edit.py

```output
A 1250 -> 1300 -> missing
B 900
```

The check verifies A/0 is absent and B/0 remains 900. Each run uses a fresh memory store. This removal does not retain audit history.

## Archive | Capture named sets in DuckDB

Install the full requirements in the example environment and run `history.py`. The program passes an in-memory DuckDB connection and a `StoreCodec` to `DuckArchive`. Call `initialize` before capturing complete validated sets.

```sh
python -m pip install -r requirements.txt
python history.py
```

{{py-capture}}

Select a named reader with `at(name)` before reading by key.

{{py-history}}

The program prints `before 1250` and `after 1300`. Capturing the same name again raises `Duplicate`. A persistent database is needed to retain captures across processes.

## Projection | Return the selected fields

Call `project(model, item.to_dict(), "amount")` to apply the named schema view. The resulting projection contains identity and view metadata. Select `fields` when only the permitted amount belongs in the response.

{{py-view}}

```json
{"cents": 1250}
```

! books | A small collection of books | Label each result with its source version. Check both snapshots for B and verify each amount is still 900.

## Environment | Identify the active interpreter

Run the inventory in the environment that executed the example. `python -m pip` selects that interpreter's installer. Distribution metadata and import resolution are separate checks.

```sh
python -V
python -m pip --version
python -m pip show -f fjell-lib
python -m pip check
```

`pip check` reports incompatible or missing declared dependencies. It does not detect a local file that shadows an installed module.

> Optional agent exercise | Compare the selected module path with its installed file list. Report relative paths and leave the environment unchanged.

## Environment | Inspect distribution metadata

The distribution is `fjell-lib` and the import name is `fjell_lib`. Use `importlib.metadata` to check the distribution without running its initialization.

```text
from importlib.metadata import distribution
dist = distribution("fjell-lib")
print(dist.version)
for path in dist.files or ():
    if path.name == "FJELL_AGENT.json":
        print(path)
```

A guide-bearing wheel can list the installed `guides` files. An editable install can point at a source tree instead. A pinned version that predates the guides can still run with matching reference docs. A missing distribution requires a setup fix before testing the import.

## Environment | Confirm the exact Git source

`first.txt` installs three Fjell projects from Git. `requirements.txt` adds the schema, codec and archive dependencies used by later programs. The full revision identifies a preview even when the version string has not changed.

```sh
python3 scripts/brief.py python-lib --section contract
```

Compare the guide evidence with the manifest and with direct-source metadata for the installed package, when present. Report the project, revision and relevant test. Do not expose unrelated installation paths or private registry settings.

## Interfaces | Select Reader, Store or Collection

`Reader` supplies `get(key)`. `Store` adds `create`, `replace` and `remove`. `Collection` supports paging children under a full parent key. Import the contract actually used by the caller.

| Job | Sufficient interface |
| --- | --- |
| Fetch one amount | Reader |
| Apply a guarded edit | Store |
| Enumerate a roster | Collection |

An amount lookup can accept a `Reader` and run against a memory store or named archive reader. Check that the returned key and payload are correct. A type annotation alone does not verify adapter behavior.

## Records | Keep snapshots independent

An `Item` represents one snapshot. `to_dict()` returns an independent document. Prepare a new `Item` after applying allowed changes and preserve the unmodified original for the write precondition.

```text
before = store.get(key)
assert before is not None
draft = before.to_dict()
draft["cents"] = 1300
assert before.to_dict()["cents"] == 1250
```

Modify a nested event in the returned dictionary and verify that the stored snapshot remains unchanged. A shallow dictionary copy can retain references to mutable nested objects.

## Validation | Separate decoding and domain rules

Use `loads` to decode Items, then apply schema and application constraints. A structurally valid Item can contain an invalid amount or an unauthorized key.

| Layer | Example failure |
| --- | --- |
| Decoder | Truncated input |
| Item | Invalid key or event structure |
| Domain | Wrong field type or invalid shirt |
| Policy | Valid edit outside the caller's grant |

Test malformed JSON, an invalid Item field and a denied scope separately. Verify which check rejected each case and that no write occurred. Use specific exception types so a setup error cannot satisfy a validation test.

## Validation | Reject Boolean integer inputs

`bool` subclasses `int` in Python and `True == 1`. Use an exact integer check where the domain does not permit Boolean fields.

### Worked example

The roster allowed values for a shirt number are integers 1 through 99. The invalid inputs must leave the committed Item unchanged.

{{original-shirt}}

Add boundary tests for 1 and 99 so a validator that rejects everything fails the exercise.

## Identity | Construct a key with two parents

Construct parent locations from the outside in with `Key.child`. The resulting contained key stores the nearest parent first. Compare complete parent keys before authorizing a scoped write.

### Worked example

In `office.py`, `season(team)` adds text season `"2026"` to a team key. Build a numeric registration ID beneath it. The same local ID under another team is a different record.

{{original-roster}}

The script also rejects a grant for harbor in 2025 when editing its 2026 record. Matching the team alone is insufficient.

## Reading | Reject a mismatched result key

`require` in `office.py` checks both presence and equality with the requested key. A fixture read treats either failure as an error. A public service may handle ordinary absence differently from a returned Item under the wrong address.

### Worked example

@ Requested / Harbor, 0 > Returned / Summit, 0 > Decision / Reject

Both fixture registrations initially have shirt 7. Test a reader that substitutes the other team with the same local ID. Comparing the payload field alone misses the substitution.

## Policy | Limit a replacement to allowed fields

`Library(store, policy)` wraps `MemoryStore` in `policy.py`. The policy permits replacement of account A entries with a valid integer amount within the portable range. It compares the proposed Item to a candidate with only the amount and fixture update time changed.

{{py-policy}}

Run `python policy.py`. Check that zero is accepted, a changed memo is rejected and B is unchanged. The wrapper also requires the replacement to retain identity.

## Policy | Read and write authority

The pinned `Library` applies its policy to creates, replacements and removals. `get` verifies the returned key. It does not apply the write policy as a read grant.

| Boundary | Obligation |
| --- | --- |
| Read service | Establish the caller's permitted owners. |
| Library | Evaluate the proposed mutation. |
| Store | Apply the condition to current data. |
| Projection | Expose only the selected fields. |

Enforce read scope before calling `get` in a service. Project allowed fields afterward. The exercise reads B only to verify no unauthorized write changed it.

## Policy | Count attempted writes at the store

An unchanged final value does not rule out a forbidden write followed by reversal. `Observed` appends the expected key at entry to `replace` and delegates to the memory store.

The test requires no replacement attempts for denied inputs and one A/0 attempt for the allowed zero amount. An attempted write can have side effects even if a later action restores the value.

This counter observes only replacements. Instrument creates and removals separately if those calls are part of the contract.

> Optional agent exercise | Add a disposable spy for `remove` and verify the underlying method is not called when the policy rejects a valid Item.

## Policy | Prepare a restricted patch

Check the grant against the full parent key. Pass a writable-field allowlist to `patch`, set the update event and construct the candidate. This step does not commit a write.

### Worked example

The `office.py` grant allows one team and season. The edit changes only the shirt field. It cannot replace the player, key or start date.

{{original-edit.py}}

The caller still supplies the original snapshot to the conditional store operation.

## Policy | Verify the committed winner

Prepare two candidates from the same original snapshot and commit one. The other conditional replacement must raise `Conflict`. Read again and compare the entire committed winner.

### Worked example

{{original-stale}}

The first roster edit changes shirt 7 to 17. The stale candidate for 19 is rejected. Applying it automatically with a refreshed expected snapshot would be a different write policy.

## Concurrency | Synchronize two replacements

Use `Barrier(2, timeout=10)` to make both threads read and prepare their candidates before either attempts a replacement. Catch only `Conflict` and allow unexpected failures to reach the test runner.

{{py-race}}

Both threads share one `MemoryStore`. This verifies that store's in-process coordination. Test a database with independent connections and its real transaction settings before making the same claim about it.

## Concurrency | Check the winner and sibling

Use distinct candidate values and let scheduling select the winner. Require one committed snapshot, one conflict and a fresh read equal to the winning Item.

{{py-winner}}

B/0 must remain unchanged. This detects an index that isolates writes but omits their parent dimension. Define retry semantics separately before changing the test to submit identical candidates.

## Transfer | Copy and verify one Item

`copy_verified(source, destination, key)` reads the source, attempts a create and verifies both records against the original. It returns false for a verified identical retry and reports a conflict for a divergent destination.

{{py-retry}}

The example copies into a prepared parent scope and then changes the destination to 1500. A subsequent copy must preserve that value and leave the source unchanged. The helper does not provide a transaction spanning the two stores.

## Concurrency | Detect intervening revisions

A snapshot comparison protects only the compared state. If every compared field returns to its original value before a stale request is evaluated, equality alone cannot detect the intervening changes.

```text
First read       1250, revision 3
First edit       1300, revision 4
Second edit      1250, revision 5
Old expectation  1250, revision 3
```

Use a monotonic revision or an equivalent database precondition when intervening writes matter. An event time from a low-resolution or nonmonotonic clock is not such a guarantee.

## Queries | Page within a full parent scope

Call `children` with a record kind, complete parent, limit and offset. Compare page concatenation with one full list and assert every Item has the expected parent.

### Worked example

{{original-page}}

The four harbor registrations are static during the reads. Memory ordering uses the key token. Concurrent inserts can shift offsets. For a persistent query, specify a stable application order with unique tie breakers and a snapshot or documented paging behavior.

## Queries | Resolve a reference separately

A contained record's parent defines its scope and its reference identifies an independent target. Authorize and resolve the target separately before projecting it.

### Worked example

{{original-linked}}

The registration references an independent player record. Changing the registration does not update the player name. A historical report needs a historical name if that is part of its contract. Test an absent or denied player separately.

## Queries | Bound reference lookups

One read per reference can produce many extra database requests. Count distinct target keys in the page. Use an authorized bulk operation if the reader supports one, or reuse repeated results in a request-local map.

| Situation | What to check |
| --- | --- |
| Same player twice | The allowed lookup can be reused within its scope. |
| Missing target | The next name stays on its own row. |
| Separate grant | An earlier result never crosses into a different scope. |

Restore the original ordering by key and preserve the selected behavior for missing targets. Compare the exact projection and the number of store calls. A process-wide cache is unnecessary for a single repeated lookup during one request.

## Projection | Verify the response shape

Use a named projection for the fields the audience may see. Compare the exact field set. Decide separately whether the view name and source key may leave the service.

{{original-public}}

The roster view selects shirt and position. Add a permitted internal field to a synthetic record and confirm it does not appear in the view. If the schema rejects the field, test rejection separately. Inspect logs and caches for private fields as well.

## Reporting | Select current or historical authority

Choose the reader by the meaning of the query. A current record provides current state. A named capture provides a fixed snapshot. A completed event can have its own recorded data that no later edit should change.

### Worked example

| Question | Authoritative source in this example |
| --- | --- |
| What does the registration say now? | Current registration for this team and season |
| What was issued for match m42? | Appearance under the match key |
| What did the earlier export contain? | Registration in the earlier named archive |

Include the selected version in the report and its cache key. Editing the current registration must not rewrite the completed appearance.

## Reporting | Open a named DuckDB capture

Configure `StoreCodec` with the domain and namespace. Capture validated Items, then select the archive reader by name. The capture fixes the supplied set and does not make a live source scan consistent.

{{original-editions}}

The exercise uses an in-memory connection and loses it at exit. For durable reporting, choose persistent storage, a consistent extraction boundary and a policy authorizing access to the named version.

## Reporting | Refuse duplicate capture names

A repeated capture name raises `Duplicate`. Verify the original remains readable. To detect subtle changes, compare keys and complete Items rather than only the number of records.

{{original-twice}}

The example verifies that both named sets have 27 records and exactly one Item changed. If an operation can add or remove records, compare the key sets as well and account for every changed address.

## Worked example | Verify current and historical results

A report can combine independently authoritative fields. Assert the exact record for a historical field as well as the current field and the aggregate.

{{original-scores}}

The current harbor shirt is 17. The stored appearance remains 7 and match m42 still totals three goals. An unchanged sum cannot detect a swap of per-record values. Add key-level assertions for any per-player result.

## SQL | Primary and foreign keys

In `crossing.py`, SQLite foreign-key enforcement is enabled. The composite primary key identifies the contained record. A composite foreign key references its full parent, and a separate foreign key references an independently keyed record.

{{original-ddl}}

The registration table uses club, season and number as its key. Its player reference is independent. The event object is encoded in one column. Split event fields only if query needs and precision rules justify it.

## SQL | Reconstruct a logical key from rows

Run `python crossing.py` with the full requirements. Reconstruct the same typed local ID and parent order used by the source Item. SQL column order does not determine `loc` order.

{{original-inflate}}

Use two rows with the same local ID and season under different teams. Bind both parent values and verify the reconstructed key and payload. A query on the local ID alone can return a valid Item at the wrong address.

## Codecs | Pack portable Items with StoreCodec

`StoreCodec` is bound to a schema and namespace. Call `pack(item)` to encode a portable Item and pass the expected address to `unpack` as shown. Equality after decoding includes fields, parent order and event values.

{{original-quick.py}}

The statement fixture contains entries under a statement and account. The portable envelope does not establish an adapter's physical names, indexes or conflict behavior. Test those at each destination.

## Codecs | Reject bodies at the wrong address

Pass the requested key independently of the stored body. A document can pass structural validation while belonging to another key.

{{original-refusal}}

The example requests entry 1 and rejects the body for entry 0. Also change only the statement parent to test that dimension. Follow it with a valid round trip. During import, preserve a safe source position for rejects rather than returning the raw body to a client.

## Queries | Scope an aggregate by key and unit

An aggregate must select the intended parent and compatible units. The statement stores integer minor units and a currency code.

{{original-sum}}

The assertion verifies a nonempty set of USD amounts. A production call should validate units explicitly and define the empty result. For an SQL implementation, compare the selected keys and the sum. Equal totals can hide different input rows.

## Application | Scope session state

A service can reuse a database connection pool without sharing one session's draft, grant or selected record. Streamlit can rerun the script after an interaction. Scope state to the actor, full key and authorized view.

| Trigger | Required response |
| --- | --- |
| Account changes | Discard fields belonging to the previous owner. |
| Access is removed | Stop reading and hide the editor. |
| A newer snapshot arrives | Present a conflict before saving. |

Recheck authority on read and save. Hiding a form does not prevent a previously prepared submission from reaching the writer.

## Application | Verify the Streamlit integration

The companion `python-streamlit` repo provides `ItemPanel`. Its demo passes a model, scope and actor, then supplies a reader, key, projection and access decision. Edits additionally require a field allowlist and save function. Use its own setup in an isolated environment.

> Optional agent exercise | Trace the permission check and conditional save in `examples/demo.py`. Revoke the synthetic grant before submitting an older form and count write calls.

The book requirements do not install Streamlit. Verify both the panel outcome and the write boundary when testing that project.

## Exercise | Return ordered, scoped batch results

The function takes trusted scope, validated key pairs and a lookup callable. A denied request yields a placeholder without invoking the reader. Allowed lookup failures propagate.

{{py-batch}}

Run `python batch.py`. It checks both grants and a separate zero amount. If replacing the loop with SQL, map allowed results by complete key and restore input positions and duplicates. Database return order is not the request order.

## Verification | Assert which reads did not happen

Wrap the actual lookup and record its arguments. For the A grant, the direct loop reads A/0 twice and A/1 once. B never reaches the reader.

{{py-spy}}

Inject a callable that raises on any read. A denied-only list must still return placeholders. An allowed list must expose the failure. Keep the access assertion even if a later strategy combines repeated authorized keys.

## Exercise | Check the source of a historical field

Use `office.py` to compare the current registration with the completed appearance. They share a reference but have separate identities and lifetimes. A report of a completed event must use the event's recorded field.

Test a current-state edit that would change the historical answer if the report incorrectly joined to the current field. Verify the other team and total independently. Keep the check independent of the interface rendering it.

## Worked answer | Read the completed appearance

After the edit, match m42 still has its recorded appearance shirt. Reading the current registration instead would return 17. Check the appearance key after the edit and verify the other team's local ID resolves independently.

```text
Harbor 17 | Summit 7 | match 7 | goals 3
```

The first archive can reproduce the original registration, but a historical report about an event should read the event fact. An earlier capture of current state is not necessarily the state at the event time.
