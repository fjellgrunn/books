## Introduction | What did Python actually run?

Two terminals can import modules with the same name and get different code. An agent might also demonstrate an operation on an in-memory object when your application reads from a database. Begin by making the environment and the boundary visible.

We will read two accounts, reject a stale change and carry two versions into an analytical report. The second half follows the result to a user interface and asks how to prevent data from one session appearing in another. The small exercises let you test each decision before combining them.

> First prompt | Identify the interpreter, environment and Fjell source revision behind this example. Show which facts come from metadata and which require a run. Predict what should happen if two edits use the same revision.

Start with Python 3.11 or later in a fresh virtual environment and Git. The first lookup needs no running database. The reporting exercise adds DuckDB. When you share output with a chat tool, keep personal paths, credentials and real customer rows out of the transcript.

## First read | Read an entry

Look up entry 0 in account A and then in B. The same number identifies two different amounts.

Use Git and Python 3.11 through 3.14. In a macOS or Linux terminal, run the following once. If your Quick Start environment is active, run just the last line from `examples/python`.

```sh
git clone -b v0.3.0 https://github.com/fjellgrunn/books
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

The figures are cents. Entry 1 is absent. Select the file name above a listing to see the whole program.

{{py-read}}

## Reading | Get a value by key

Import `Key` and `loads` from `fjell_types` and `MemoryStore` from `fjell_lib`. The `sample` helper reads four Items from the included JSON file.

{{py-load}}

A parent key identifies the account. Call `child` to add the entry number. Pass the result to `get`.

{{py-find}}

`get` returns an Item or `None`. Checking `is None` keeps a valid amount of zero distinct from a missing entry. The word `missing` is a display choice made by this example.

## Creating | List one account's entries

Run `python edit.py` in the same directory. The program starts from an empty store and makes all changes in memory.

{{py-create}}

Create two keys with the same local number. Their parents make them different.

{{py-owner}}

Use `children` to list just the entries that belong to A.

{{py-page}}

The sample has one match. For a longer list, check the store's paging options. Check the reader's permission to see the account before listing its entries.

## Editing | Change the amount

Read the current Item. Make a new Item from its data, keeping the key and creation time. The example uses a fixed update time for repeatable tests.

{{py-change}}

### Avoid an accidental overwrite

Calling `create` again on this key raises `Duplicate`. Read the stored record to check that the original amount survived.

{{py-duplicate}}

The new amount is still only in the candidate. Use `replace` to save it.

## Conflicts | Reject a stale change

`replace` takes two Items. The first is the version you read. The second is the version you want to save. The store checks the first one before writing.

{{py-stale}}

The first call saves 1300. The second tries to write 1250 based on the old version. It fails because the current record has changed.

@ Read / 1250 > Save / 1300 > Stale save / Conflict

> On conflict | Fetch the latest Item and show the changed fields. Reapply a change only after deciding that it still makes sense. A blind retry could undo another edit.

Import `Conflict` and `Duplicate` from `fjell_core`. Handle each explicitly so a missing file or service error still reaches the caller.

## Deletion | Remove the expected version

Removing an Item also requires the version you expect to find. The example first attempts to delete the outdated version. It then deletes the saved one.

{{py-delete}}

### Expected output from edit.py

```output
A 1250 -> 1300 -> missing
B 900
```

The other account keeps its entry. The memory store is discarded at exit, so running the example again starts from the original four records.

> Deletion policy | This store removes the Item. If a record must remain available for an audit, decide how to preserve that history before enabling delete.

## Reports | Save two versions in DuckDB

This optional example uses an in-memory DuckDB database. Install the additional packages in the same environment.

```sh
python -m pip install -r requirements.txt
python history.py
```

Save a complete set before the change and another after it. `codec` validates both sets against the account model.

{{py-capture}}

Select a version by name before reading the key.

{{py-history}}

The script prints `before 1250` and `after 1300`. A repeated capture under the same name raises `Duplicate`. Use a database file if the reports need to survive process exit.

## Output | Limit the fields you share

A stored entry includes both `memo` and `cents`. The sample model defines an `amount` view that permits just the amount.

{{py-view}}

The `project` function comes from `fjell_schema`. The returned view includes a key and metadata. To send only the amount to a screen, use the `fields` dictionary after checking access.

```json
{"cents": 1250}
```

! books | A small collection of books | Use a named report for a fixed value and the current store for a live value. Label the version on screen so the reader knows which amount they are seeing.

> A useful test | Read both versions for B. Each must return 900. A change to A must leave the other account alone.

## Reproducibility | Identify the interpreter

A terminal, notebook and coding agent can each start a different Python. Before diagnosing a missing method, collect a small inventory from the same environment that executed the reader. Run these commands in the Python example directory.

```sh
python -V
python -m pip --version
python -m pip show -f fjell-lib
python -m pip check
```

The installer running through `python -m pip` belongs to that interpreter. The distribution listing identifies a version and installed files. The dependency check can find incompatible or missing declared requirements. It cannot tell you that a local file with the same module name shadows an installed one.

> Prompt for Claude Code | Inspect the interpreter for this checkout. Compare the selected module location with its distribution files. Identify any local module that would take precedence. Report relative paths only. Leave the environment unchanged until you can explain the discrepancy.

## Reproducibility | Read metadata without importing

A distribution name can differ from the Python name you import. The distribution here is `fjell-lib`. The module is `fjell_lib`. You can inspect the former with the standard library before executing package initialization code.

```text
from importlib.metadata import distribution
dist = distribution("fjell-lib")
print(dist.version)
for path in dist.files or ():
    if path.name == "FJELL_AGENT.json":
        print(path)
```

Run those lines in the selected interpreter. A guide-bearing wheel lists the module's `guides` directory. A source revision pinned before the guide release may print only a version. Editable installs can describe a pointer to a source tree instead of listing all its files.

Distinguish “file absent in this distribution” from “package unavailable.” The first can still be usable with matching reference documentation. The second requires you to solve the installation problem before claiming anything about the running program.

## Reproducibility | Follow the Git revision

The introductory requirements install three Fjell projects from Git. Their dependency declarations can bring in additional projects. Read `first.txt` for the first example and `requirements.txt` for the optional reporting installation.

A Git dependency can keep the same preview version across several commits. Inspect the selected commit as well as the version. Python packaging can record direct-source information in `direct_url.json` within the installed distribution metadata.

### Compare the evidence

From the root of the checkout, inspect the brief for the memory store. Its evidence section records a full source revision and a test path. Compare the revision with the manifest in this edition.

```sh
python3 scripts/brief.py python-lib --section contract
```

Ask an agent for just the matching commit, project name and test path. A raw environment dump can include unrelated package locations and private registry information. It also adds little to the decision about this one library.

## Reproducibility | Start with one contract

In `fjell_core`, `Reader` describes the operation needed to obtain an Item by key. A `Store` adds creation, replacement and removal. A `Collection` adds a way to page through children. Each step gives the caller more capabilities and asks more of the implementation.

| Job | Sufficient interface |
| --- | --- |
| Fetch one amount | Reader |
| Apply a guarded edit | Store |
| Enumerate a roster | Collection |

A function that only reads an amount can take a reader. That makes it possible to test against a memory store and later against a named archive reader. The application's argument still has to obey the expected behavior at runtime. A type annotation alone cannot guarantee a correct result.

> Agent task | Look at the function `amount` in `first.py`. Identify the only store operation it invokes. Suggest the narrowest useful annotation and one test double that would expose a wrong parent.

## Reproducibility | Keep an immutable snapshot

The Python `Item` represents one complete snapshot. Calling `to_dict()` returns a fresh document. Mutating the returned dictionary does not change the Item held by the store. That distinction makes it possible to compare a proposed edit with the original.

```text
before = store.get(key)
assert before is not None
draft = before.to_dict()
draft["cents"] = 1300
assert before.to_dict()["cents"] == 1250
```

These lines assume the original account A fixture. Build a new Item from the proposed document after applying the appropriate validation and event time. Use the original snapshot as the expected value in the write.

If a model proposes storing the same mutable dictionary in two places, ask it to change a nested field in one copy. Inspect the other copy immediately. A shallow copy of a dictionary can still share a nested event object, which makes an apparently independent test misleading.

## Input | Draw a line around JSON

The first example uses `loads` from `fjell_types`. Its job is to read a set of Items. A structurally valid Item can still contain an amount or field that violates your business model. Use the domain schema where those rules matter.

For the account fixture, `cents` is an integer and `memo` is text. For a roster registration, the shirt must lie in a particular range. Identical JSON mechanics carry different domain obligations.

| Layer | Example failure |
| --- | --- |
| Decoder | Truncated input |
| Item | Invalid key or event structure |
| Domain | Wrong field type or invalid shirt |
| Policy | Valid edit outside the caller's grant |

Have the agent provide one synthetic example for each. Check the last layer reached and whether any write happened. A test that catches a broad exception might accept an import failure as evidence of correct authorization.

## Input | Check Boolean values explicitly

Python's `bool` is a subclass of `int`. A predicate using `isinstance(value, int)` accepts `True`. Equality can make that look harmless because `True == 1`. A database or another language may preserve the distinction.

In the roster exercise, a successful player number must be an integer from 1 through 99. A Boolean must fail even though it could be represented by the first allowed integer.

{{original-shirt}}

The last assertion checks that the stored snapshot is unchanged. Rejecting the value after an edit has already reached the store would leave an incorrect record behind.

> Test idea | Add the valid values 1 and 99 in separate cases. A validator that rejects everything will pass the three negative cases while breaking legitimate registrations.

## Input | Model more than one parent

Run `python office.py` in the Python example directory after installing the full requirements. The exercise uses a team, a text season ID and a numeric registration ID. Obtain the registration's parent first.

{{original-roster}}

The function `season` starts with a team key and adds `"2026"` as a child. A registration beneath that key carries season first and team second in its locations. The same number under summit is a different registration.

Team identity alone would be insufficient for a grant covering just one season. Construct a grant for harbor in 2025 and try editing the harbor record in 2026. The team comparison passes but the parent-key comparison fails. The script exercises that exact distinction.

## Input | Check both identity and absence

The helper `require` in `office.py` reads a key and raises a lookup error if the record is absent or its returned key differs from the requested one. That is a useful contract for a fixed fixture that is supposed to be complete.

A public search may need a different response. An ordinary missing entry might be a valid outcome. Receiving a record under the wrong key is a data-integrity problem. Stop processing and investigate the reader before returning any fields from it.

@ Requested / Harbor, 0 > Returned / Summit, 0 > Decision / Reject

> Prompt for ChatGPT | Given the Reader interface and this helper, design a stub that returns the wrong registration with the right local ID. Show how a test of the shirt alone could pass for both teams. Which full-key assertion would prevent the mix-up?

A plausible payload makes this error harder to see. In the roster fixture both teams initially have a registration wearing shirt 7.


## Policy | Guard the change you intend

The program `policy.py` wraps a real `MemoryStore` with a Fjell `Library`. The rule permits only replacements of entries under account A. It accepts a whole number of cents, applies a fixed example timestamp and compares the complete candidate.

{{py-policy}}

The helper `candidate` starts with the original document and changes just the amount and the update time. Comparing it with the proposed result rejects a simultaneous change to the memo. The library also requires the replacement to retain identity.

> Try the example | Run `python policy.py` in the example directory. The policy accepts zero, rejects an unrelated field change and leaves account B intact. The fixed timestamp is a fixture detail.

## Policy | Separate read and write policy

The `Library` in this version invokes its policy for create, replace and remove. Its `get` checks the identity of the returned Item. It does not invoke that write policy to decide whether the caller may read the record.

The exercise reads B's entry to confirm that a denied replacement left it intact. A user-facing endpoint for A must apply its read grant before it attempts that lookup. A restricted view controls which fields are returned after that decision.

| Boundary | Obligation |
| --- | --- |
| Read service | Establish the caller's permitted owners. |
| Library | Evaluate the proposed mutation. |
| Store | Apply the condition to current data. |
| Projection | Expose only the selected fields. |

> Ask the agent | Trace one allowed read and one forbidden edit. List the checks in execution order. If you reuse the write policy as a read filter, show precisely where the code calls it.

## Policy | Observe attempted writes

Reading an unchanged record after a rejection is reassuring. It does not tell you whether the system sent a forbidden change to the store and then reversed it. The `Observed` store in `policy.py` keeps a list of attempts to replace a record.

It subclasses the memory implementation for the exercise. Its replacement method appends the expected key and delegates to the original method. After a denied edit the test expects the list to be empty. After a permitted zero-cent change the list contains A/0 exactly once.

### Why this matters

An attempted write can trigger a hook before it fails. A compensating edit may restore a value while leaving a notification or external side effect behind. Count actions at the boundary whose behavior matters.

Ask the agent which operations the example actually observes. It instruments replacement only. If you need evidence about attempted creates and removals too, add independent counters for those methods and start measuring after seeding the fixture.

## Policy | Patch a narrow field set

For the team example an authorized operator may change the shirt number. The caller supplies the proposed number and a trusted grant for one team and season. It cannot replace the player reference, key or start date in the same request.

{{original-edit.py}}

Here the grant check compares full parent keys. The schema receives an explicit list of writable fields. Only after that call succeeds does the function set the new event time and construct an Item.

Keep a distinction between preparing a candidate and committing it. The function returns a value. A caller still has to submit it with the expected original or handle the possibility that somebody else edited the registration in between.

## Policy | Preserve a winning edit

Two edits start with shirt 7. One proposes 17 and one proposes 19. The first replacement succeeds. The second supplies the same original snapshot and should conflict with the value that is now stored.

{{original-stale}}

The important assertion compares the stored result with the winner. A failure to save 19 would be insufficient evidence if the implementation had already lost 17.

A client can offer to reload the new record and let an authorized operator decide whether to reapply a change. An automatic loop that keeps refreshing the expected value and resubmitting the old intent can quietly turn a conflict into an overwrite.

## Concurrency | Bring two writers together

A sequential test establishes how stale data is handled. To exercise overlapping calls in one Python process, give two threads a barrier. Both have to finish reading and constructing their candidates before either can attempt a replacement.

{{py-race}}

The ten-second limit turns an abandoned barrier into a visible failure. The code catches only the expected conflict. A decoding error or an unexpected exception must reach the test runner.

This test shares one `MemoryStore`. Its lock coordinates those threads. The exercise tells you nothing about two different processes that each hold an independent copy. Use separate database connections for that claim.

## Concurrency | Test the winner, whoever it is

The test hands each worker a different amount. Scheduling determines which candidate the store accepts. The test should care about the number of winners and the final state. It has no reason to demand that the first submitted worker wins.

{{py-winner}}

The comparison with B matters because B has the same local number. A lock can serialize every call and still protect the wrong record if the index omits its owner.

> Review prompt | Run this in the intended virtual environment. Report the number of successes and conflicts and show which value the store kept. Explain why a fixed sleep between two calls would be weaker evidence. Name one property the thread test cannot establish for a remote database.

For a useful follow-up, repeat the race with the same candidate in both calls and write down the desired semantics of that retry first.

## Concurrency | Transfer an immutable record

The `copy_verified` helper in `fjell_core` reads an original, attempts a create and compares both stores with that original. An existing identical record can be recognized as a retry. A divergent copy raises a conflict.

{{py-retry}}

The example seeds the account first. It then deliberately changes the destination to 1500. The final copy attempt must preserve that edit and the source must still hold the winner of the earlier race.

The helper copies one Item and assumes an authoritative, stable source. It cannot make two independent stores commit atomically. A complete migration also needs a plan for parents, references and changes during the scan.

## Concurrency | Know when equality runs out

A conditional replacement compares the expected snapshot with current data. Consider a record that changes from 1250 to 1300 and then returns to 1250 before an old client writes. Does the final snapshot still reveal the intervening change?

If the event metadata or a durable revision differs, the comparison can detect it. If every compared field has returned to its original value, a snapshot comparison alone has lost that information.

```text
First read       1250, revision 3
First edit       1300, revision 4
Second edit      1250, revision 5
Old expectation  1250, revision 3
```

Ask whether the rule protects the current value or the entire history of edits. When an intervening change matters, require a monotonic revision or an equivalent store guarantee. Two edits that share a timestamp can expose the weakness of treating a low-resolution clock as that revision.

## Querying | Read a roster in pages

The full harbor roster has four registrations in this fixture. The example reads two pages and compares their concatenation with the complete list. It also checks the parent of every result.

{{original-page}}

This works because the underlying collection remains unchanged during the three reads. If an insertion moves an existing record ahead of the second offset, the next page can repeat a row or miss a new one.

The memory implementation sorts by the key's token. That gives a reproducible order for this purpose. It is a different choice from sorting a public roster by player name or shirt. Give the agent the required sort fields and a unique tie breaker before asking it to build the next page.


## Querying | Follow one reference

The roster registration is contained by a particular season and team. The player it names has an independent identity. In the fixture you can read the player's key from the registration and fetch a separate directory view.

{{original-linked}}

This separation explains why a roster edit need not update the player's name. Conversely, a change to a name can appear everywhere that reads the current directory view. A historical report may need the name as it stood at match time. Decide which answer the report promises before choosing the reader.

> Ask the agent | Trace the player lookup and the registration lookup separately. Add a missing player to a synthetic case and state what the caller should see. Show where a real access policy would decide whether the directory view is allowed.

Following a reference gives you an address. The application has to establish access to the target.

## Querying | Count the work behind a list

The roster contains four members. A loop that resolves a player for each membership can issue four additional reads. A small in-memory example can make this look free. Across a network the same pattern may dominate response time.

Count the distinct player references on the requested page. Look for an authorized bulk operation on the actual reader. If it has only `get`, consider a request-scoped map for repeated lookups. Reassociate results by full key and preserve the original roster order.

| Situation | What to check |
| --- | --- |
| Same player twice | The allowed lookup can be reused within its scope. |
| Missing target | The next name stays on its own row. |
| Separate grant | An earlier result never crosses into a different scope. |

Ask the agent to count calls before and after the change and compare the projected list exactly. Avoid adding a process-wide cache to solve one short loop.

## Querying | Build a public card

A registration carries more information than the team sheet needs. The schema defines a roster view with two fields. The exercise checks those fields with exact equality.

{{original-public}}

The returned object can also describe the view and the key of the source Item. Passing `card` through to a public endpoint has different consequences from passing `card["fields"]`. Inspect both objects and decide which is appropriate.

For a useful regression, add a private synthetic field that the domain permits and repeat the projection. It should have no effect on the visible card. If the domain forbids that extra field, check rejection separately and use an existing private field for the projection test.

> Review question | Would a logging statement, a cached copy or an exception still carry fields that the final projection leaves out?

## Reporting | Choose the point in time

A coach asks who wore shirt 7 in a completed match. The current roster lists shirt 17 for that player. Both facts can be correct. Your reader needs to select the record whose meaning matches the question.

| Question | Authoritative source in this example |
| --- | --- |
| What does the registration say now? | Current registration for this team and season |
| What was issued for match m42? | Appearance under the match key |
| What did the earlier export contain? | Registration in the earlier named archive |

Label the chosen version on the report and include it in any cache key. “Latest” is convenient when an operator asks for the current roster. It makes a poor reproducibility guarantee for a historical report.

> Agent brief | Point to the two keys and one archive label needed to explain why the same player has two valid shirt numbers. Predict what should stay unchanged after editing the current registration.

## Reporting | Close an edition in DuckDB

The office example builds a validated set of Items using a `StoreCodec` for the cup model. It saves the original records and the set after the edit under separate capture names.

{{original-editions}}

Each selected archive is a reader for one closed set. Choosing it before querying makes the version explicit throughout the report. A fresh in-memory connection keeps the example self-contained and means the data disappears when that connection closes.

A durable report needs a persistent database, an agreed snapshot boundary and an access policy. Capturing a list copied from a changing live store can still give you an inconsistent starting point. The named capture preserves what it was given.

## Reporting | Refuse a reused capture name

A report carries a label so a reader can reconstruct it later. Replacing the content under the label would make earlier citations unreliable. The program deliberately tries to capture the newer data under the first name.

{{original-twice}}

Both sets contain 27 verified records. Count equality is useful for detecting dropped objects. It cannot distinguish a shirt correction from an unintended player transfer.

The program compares the Items at every original address across both editions. Exactly one registration differs. That comparison also forces the example to detect a missing original key. For an operation that intentionally adds or removes records, compare both key sets first and account for each added or removed address.

> Prompt for an agent | Show the exact set of changed keys, the direction of each change and the record that proves the old edition remained readable.

## Reporting | Check the business answer

The last checks in `office.py` compare a current field, a historical field and a match total. They link the storage exercise to questions an operator can answer.

{{original-scores}}

The appearance's shirt remains 7 because it records what happened in the match. Updating the current registration to 17 must leave the completed event alone. The number of goals for m42 is still three.

A total by itself could pass if two goal counts were swapped. Keep the individual identity checks that matter to your application. For a player-level report, add an assertion for the goals credited to each permitted player.

Run the exercise again in a clean interpreter. It should reproduce the same three facts from the fixtures without a persistent database or a server.

## Relational mapping | Map a key into a join

The separate `crossing.py` example uses SQLite with foreign keys enabled. The registrations table connects a team and season to a player. Read the primary and foreign key constraints together.

{{original-ddl}}

The three primary key columns identify a registration. The player reference points elsewhere. A foreign key to the parent uses both club and season, so a season belonging to another club cannot satisfy it.

The event object remains encoded in one column. Whether to split that column depends on what the application needs to query and which timestamps must retain their exact representation.

## Relational mapping | Reconstruct the parents

Run `python crossing.py` with the complete requirements. Follow the code that turns a row back into a registration. It has to reconstruct the same parent sequence as the original document even though the table lists club before season.

{{original-inflate}}

The helper starts with a team and adds children. The resulting key carries its nearest parent first. The database order of columns is a physical choice that should stay inside the mapping layer.

Ask for a test with the same registration number and season at two teams. The query must bind both parent values. A reader that uses the local number alone could return a perfectly valid registration belonging to a different team.


## Relational mapping | Pack a portable document

The example `quick.py` introduces another hierarchy. Here a statement belongs to an account and an entry belongs to that statement. The codec is bound to a domain model and an application namespace.

{{original-quick.py}}

The caller supplies the expected address to `unpack`. That gives the reader an independent check on whether it received the correct document. The whole Item should equal the original after the round trip, including the parent array and events.

The word “portable” describes the logical representation in this example. Do not infer that one adapter's physical file names, indexes or collision behavior transfer to every store. Verify those properties on each destination you actually use.

## Relational mapping | Refuse a misplaced document

A file can contain perfectly valid JSON at the wrong address. A shape check may accept it. Tell the decoder which key the application asked for and verify that the stored body agrees.

{{original-refusal}}

The body belongs to entry 0. The caller asks for entry 1 under the same owner. The test catches the expected validation error and reports failure if the decoder returns normally.

> Brief for a second agent | Design a second mismatch with an unchanged local entry number and a changed statement. Identify the exception the codec should report. Then show a valid round trip for that second address so that a reader that rejects every input would fail the exercise.

If you quarantine a malformed record during import, preserve a safe reference to its source position. Avoid exposing its contents in a user-visible error.

## Relational mapping | Treat units as part of the data

The travel statement in `quick.py` uses integer minor units and a currency code. Selecting every entry with the right kind is insufficient. The calculation needs a particular statement and a compatible unit.

{{original-sum}}

The assertion checks that the nonempty set contains only USD. The sum then has an unambiguous meaning for this sample. In application code, use explicit validation for unexpected currencies and decide what an empty set should mean. Python can remove assertions in optimized mode.

A database may be able to compute the same sum efficiently. Compare the selected keys as well as the number returned. Two wrong rows of equal value can leave the total unchanged. Ask the agent to preserve the parent predicate and currency rule in any SQL translation.

## Application | Choose a session boundary

A Python service can keep a reader in memory across several calls. A Streamlit application can rerun its script after each interaction. In either case, decide which facts belong to one session and which can safely be shared.

A database connection pool may be shared with appropriate safeguards. A form containing a prior record, a user's grant or an unpublished change belongs to a narrower scope. Include the actor, full key and approved view in the decision to reuse it.

| Trigger | Required response |
| --- | --- |
| Account changes | Discard fields belonging to the previous owner. |
| Access is removed | Stop reading and hide the editor. |
| A newer snapshot arrives | Present a conflict before saving. |

Start with a fixed local grant in the exercise. For real use, check permissions at the read and write boundaries even if the interface no longer displays a button.

## Application | Inspect a Streamlit panel

The companion `python-streamlit` project exposes `ItemPanel`. Its synthetic example uses the same roster problem. The panel receives a model, scope and actor. Rendering needs a reader, key, view and access decision. Editing additionally requires a list of writable fields and a save function.

Inspect `examples/demo.py` in that project's own checkout. Follow its setup instructions in a separate environment. The book's basic installation does not include Streamlit.

> Prompt for a coding agent | Trace the permission callback and the conditional writer. Change the harbor shirt from 7 to 17 in a test session. Confirm that the completed match and summit registration still show 7. Turn off coach access and try to submit the earlier form. Report the panel status and number of write calls.

A display check alone misses the last case. Keeping the old form from appearing is useful. Refusing its stale submission is the behavior that protects the record.

## Application | Make a batch response

The batch exercise receives a trusted grant and validated account-number pairs. The function delegates the actual lookup to a callable. A denied owner produces a placeholder without invoking the reader.

{{py-batch}}

Run `python batch.py` in the example directory. The script checks both grants and then builds a separate store where A/0 contains zero. Its public JSON distinguishes zero from null. An error raised during an allowed read is allowed to propagate.

The function preserves input order and repetitions. If you replace the loop with a database query, build a map of allowed results by complete key and restore those positions. A query's natural return order is a poor substitute for the request order.

## Application | Test what never ran

The two unavailable results in the batch have different explanations. A/1 is allowed and absent. B/0 exists but is outside the A grant. A test wrapper appends each requested pair before delegating to the actual lookup.

{{py-spy}}

The exact trace shows two visits to A/0 and one to A/1. No call reaches B. A different implementation could reuse the repeated lookup. The enduring requirement is that a denied record never reaches the reader.

### Change the experiment

Ask the agent for a callable that raises a database exception whenever it is invoked. Pass a denied-only list and then an allowed list. The first should return placeholders without triggering the exception. The second should reveal the failure. A handler that returns `None` for every exception would incorrectly make the database outage look like missing data.

## Field exercise | Review a report change

A proposed optimization reads the current registration to determine the shirt for every match appearance. This removes a field from the historical report input. The programmer notes that the player's current team and registration number still match.

Use `office.py` to evaluate the proposal. Identify the field that belongs to the completed match, then find the separate field that can change with the roster. Decide whether the report should reflect an event or the latest registration.

> Agent brief | Compare the two named editions for match m42. Report the current shirt, shirt worn in the appearance, other team's shirt and match goal total. Find an input where reading a current record would silently rewrite history. Supply a test that fails for that implementation.

Keep the answer independent of presentation. A Streamlit panel, an exported document and a query tool should be able to check the same underlying question even if each labels the result differently.

## Worked answer | Name the historical source

The completed appearance is the source for the shirt worn during the match. The current registration is the source for the next roster. The program's final line records all four observations.

```text
Harbor 17 | Summit 7 | match 7 | goals 3
```

Require the result for the appearance key under match m42 after the registration edit. Reading the registration instead would yield 17. Keep the comparison with summit to expose a second error where a local registration number is used as the entire address.

### Explain the decision

The older archive still lets you reconstruct the original registration, but that is a different guarantee. A player's current uniform could already have changed before the first capture. A report about a completed event should read the event's recorded facts.

When you hand this back to a coding agent, include the rule, the exact test and the relevant source revision. The next change can then be judged against the same meaning.
