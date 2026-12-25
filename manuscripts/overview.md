## Introduction | What an agent needs to know

A database row, a document in a bucket and a line on a screen can all describe the same payment. How can you tell whether the right payment survived the trip? Ask that question before you ask a coding agent to write an adapter.

Fjell gives a record a portable identity. We will work out what that buys us by taking one account entry apart, then by putting a player on two teams. The roster exposes a distinction the account cannot show on its own. The person, the membership and the public view of that membership have different lifetimes.

You can read straight through or run the two Python exercises with SQLite. Neither needs a cloud account. Bring the results to Claude Code or ChatGPT and use this opening request.

> First prompt | Identify the record, the person allowed to see it and the smallest wrong answer that could look right. Tell me which assumption needs my decision before you write code.

The rest of the book turns that request into tests for a data model, a storage adapter and a migration.

## First read | What is an Item?

Can you ask a coding agent to move a record from a table to a browser and know the right customer will see it? Start with two rows that expose a wrong answer.

| Account | Entry | Cents |
| --- | --- | --- |
| A | 0 | 1250 |
| B | 0 | 900 |

To read 1250, ask for entry 0 in account A. Asking for entry 0 alone matches both rows.

An Item holds a key, event times and your fields. The key lets each store recognize the same record.

A `PItem` has its own key. Account A has the type `account` and the ID `A`.

A `CItem` needs its parent's key as well. Entry 0 belongs to an account. Change the account and you select a different entry.

@ Account / A > Entry / 0 > Cents / 1250

> When this helps | We will trace this lookup, design a team roster and test a migration. A database constraint may already suffice for one table and one reader.

## Structure | Read a key

Here is the complete key for entry 0 in account A. You can store it as JSON.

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

Changing `"A"` to `"B"` selects the 900-cent entry. Keep the number `0` as a number. The string `"0"` is a different ID.

### More than one parent

If entries belong to a statement within an account, list the statement first and the account second. Add a merchant as a separate reference if it has its own identity. Check access to it separately.

## Storage | Use the same key in SQL

Use two columns for the entry key. The database can then reject a second entry 0 for A and still accept entry 0 for B.

{{sql-create}}

This example keeps each complete Item as JSON in `body`. Both key columns come from the same document.

{{sql-save}}

> Scope | This mapping assumes one parent, a text account ID and an integer entry ID. The table contains only entries. A shared table also needs a way to distinguish record types.

## Retrieval | Read the document back

Include both columns in the query. The question marks are parameters. The example supplies account A and the number 0.

{{sql-select}}

Dropping the account from the query gives two matches. Taking the first one can return someone else's data.

{{sql-count}}

The example checks the entire returned document, including its key and timestamps. It also checks that B's entry is still 900 and A's entry 1 is absent.

## Operations | Create, read, update, delete

The key identifies the record. The store determines which operations it can perform safely.

| Operation | Result to require |
| --- | --- |
| Create | Save A/0 once. A second create leaves the first value intact. |
| Read | Return A/0 for A. Report an absent A/1 separately from a failed request. |
| Update | Change 1250 to 1300 only if the stored version still matches the one you read. |
| Delete | Remove the expected A/0. Keep B/0 intact. |

! overview | Two routes across a river and a bridge | After copying data, read both keys again. A count of two cannot tell you whether their values were swapped.

> A key is not a permission | Get the allowed account from the signed-in session before reading the store or cache. Include account, view and access scope in the cache key. Invalidate affected copies after a successful change.

## Try it | Run the SQLite example

Run the table and document checks with Python 3.11 or later and SQLite 3.37 or later. The script uses Python's standard library and a temporary in-memory database.

```sh
git clone -b v0.3.0 https://github.com/fjellgrunn/books
cd books
python3 examples/python/tables.py
```

### Expected output

```output
A 1250
B 900
duplicate rejected
```

The last line means the primary key protected the first row. Run the command again to start with a fresh database.

> Next step | The SQL example explains the mapping. To use a Fjell library, open the Quick Start or go directly to the Node.js, Python or Rust book. Each uses these same records.

## Identity | What stays the same?

The account example gives you three different tests for sameness. Two requests refer to the same entry when their full keys agree. Two snapshots can have the same key and different amounts. Two screens can show the same amount for completely unrelated entries.

| Compare | Question it answers |
| --- | --- |
| Full key | Which thing am I looking at? |
| Revision | Is my copy still current? |
| Projected value | Did this particular answer change? |

Suppose you correct a spelling error in the private memo. The stored Item changes. The key stays fixed and a screen that displays cents may look identical. An agent that checks only the rendered amount could mistake a stale record for a successful update.

> Ask for evidence | Change only the memo. Identify which comparisons should still pass. Read the stored record and the public view separately, and show how you kept the memo out of the response.

## Identity | Choose a primary Item

Model a league in which a player can play for two teams in a season. Which record should carry the player's name? Begin by asking whether a change in enrollment would force a change in identity.

A player keeps the same ID after leaving a team. In this model a player is a `PItem`. The key contains the kind `player` and the primary ID `p8`. Names change and two people can share one. A display name makes a poor address.

```json
{"kt": "player", "pk": "p8"}
```

A league can also have an independent identity. This choice lets the application refer to a player and league separately. It says nothing about who can edit either record.

### Check the premise

If a club issues numbers that only make sense on its own roster, a club number cannot identify a player across clubs. Ask who issues the ID, how long it lasts and where uniqueness is enforced.

## Identity | Give a membership a home

The player wears 12 for team A and 31 for team B. There is no single correct value for `player.jersey`. That field describes participation on a particular team during a particular season.

| Team | Member ID | Player and jersey |
| --- | --- | --- |
| A | 0 | p8 wears 12 |
| B | 0 | p8 wears 31 |
| B | 1 | p9 wears 12 |

Make the membership a `CItem` under the team. The number 0 identifies an enrollment within its parent. A uniform change updates the jersey on that membership while its local number stays fixed.

The player key is a reference on each membership. A rename can be read through that reference without rewriting each enrollment.

> Design check | Remove A's enrollment on paper. The player, B's enrollment and the other player who wears 12 must survive. Ask the agent which foreign key, document delete or event could violate that rule.

## Identity | Order the parents

In this model team A can recur each season. A season belongs to one league. The complete membership address therefore needs the team, the season and the league. The closest parent comes first in `loc`.

{{roster-address}}

A screen may navigate from league to season to team. The screen walks in the opposite direction to the array in this key. Build the key once at the boundary and let the rest of the code use that order.

> Make the error visible | Reverse the array in a copy and ask the decoder for a membership. A strict reader rejects the wrong order. Sorting the parents would destroy the distinction between two different paths. Sorting JSON object fields is a separate operation.

## Identity | Trace a transfer

A player moves from A to B halfway through a season. Should the application edit the team field on the existing enrollment? In our model the team appears in the key. Replacing it creates a different address.

@ Old team / Close A/0 > Player / Keep p8 > New team / Find B/0

The table already contains B/0 for p8. Creating it a second time is the wrong operation. The application must decide whether to confirm that membership, reopen a closed one or refuse the transfer. A library cannot infer league rules from record shapes.

### Ask the domain question first

May a player participate on both teams at once? If so, closing A might itself be a bug. If exclusivity is required, concurrent changes on two teams have to coordinate on something they share, such as the player and season. A unique constraint within one team cannot enforce that rule.

## Identity | Separate keys from references

Containment answers where a record is identified. A reference says which other record it mentions. A graph can traverse both relationships, so the distinction matters even when two queries return the same names.

| Question | Access path |
| --- | --- |
| Who belongs to B? | Select memberships under team B in this season and league. |
| Where does p8 play? | Search a secondary index on the player reference. |
| What name may I show? | Resolve a permitted player view for this audience. |

A table can index the player column. A document store might need a separate query index or a maintained list. That list has its own delay and repair policy. The membership remains authoritative for the jersey.

> Ask an agent | Sketch both query directions. Identify the read that becomes expensive with ten thousand teams. Give a bounded alternative and describe how an enrollment change reaches the index. Keep player visibility explicit.

## Mapping | Put the key in columns

Here is the roster's relational shape. League, season and team identify the parent. The membership number completes the primary key. The player ID can appear more than once.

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

Reading down a row gives you the fields of a membership. Reading across the primary key gives you its path. The database checks uniqueness even when two writers try to insert the same address.

In a schema that also stores teams and players, add foreign keys to the actual parent and target tables. Decide what happens on deletion before enabling a cascade. The isolated exercise uses one table, so it cannot prove referential integrity across those other tables.

## Mapping | Design the document shape

An embedded array of memberships is convenient when the main request always reads the entire team. One document read gives the team and its roster together. Updating two different jerseys may now make both writers contend over the same document.

A separate document for each membership gives you a smaller write boundary. To show the whole team you need a query and possibly several pages of results. You also need a way to notice a membership whose parent has disappeared.

| Decision | Evidence to request |
| --- | --- |
| Embed the roster | Maximum team size, document limit and frequency of overlapping writes |
| Store each member | Parent query, stable ordering and a check for orphans |

Use the same logical key for both representations. An embedded array position can shift when a member leaves. Persist the member number inside the element and locate it by identity before making a change.

## Mapping | Get the types across

SQL often has one declared type per column. A JSON document can carry a string, a number or a Boolean in the same position. A URL segment starts as text. Moving between those media requires an explicit conversion rule.

```json
[0, "0", false, null]
```

Only the first value belongs in the roster's member number. A permissive conversion can turn several of the others into zero. In Python even a successful integer type check can admit a Boolean unless you distinguish it deliberately.

### Decide on a range

This exercise accepts integers from zero through 9,007,199,254,740,991. JavaScript can represent every integer in that interval exactly. A larger database key can travel as deliberately tagged decimal text under a different contract. Agree on that representation before the value reaches a JavaScript number, because rounding there can already have lost the original digits.

## Mapping | Compare structured keys

For this narrow exercise, a deterministic JSON encoding makes a useful local map key. Sorting object fields removes one harmless source of variation. The order of every array remains significant.

{{roster-token}}

The strings `"0"` and `0` remain different in the output. The encoded team is part of the result. Reversing the list of parents changes the result too. These properties matter more here than making the text compact.

### Where the shortcut ends

Two languages may spell a number, escape a character or normalize text differently. A byte comparison between independent encoders requires an agreed format and shared test vectors. A JSON string also makes a poor raw file path. Slashes and path length have meaning to the filesystem. Keep this helper local to the Python comparison and choose the adapter's documented encoding for physical names.


## Mapping | Verify a round trip

The roster program creates a strict SQLite table, writes the three memberships and exports one JSON document per line. A second reader reconstructs the rows from that file. Run it in the book checkout.

```sh
python3 examples/roster.py
```

```output
3 memberships, 2 players
duplicate, missing, swapped and malformed rejected
A/0 12, B/0 31, unauthorized read denied
```

The event times in this particular export are fixed. Its reader checks that exact layout and refuses extra fields. It would reject a live roster with genuine event changes. To adapt it, first identify the fields a real migration must preserve and those it may legitimately transform.

> A task for Claude Code | Read `examples/roster.py` and the fixture definitions. Show me the exact line where an independent reader checks the written file. Predict the result of replacing the B jersey before that read. Make no changes yet.

## Mapping | Catch a convincing wrong answer

Imagine that an exporter swaps two jerseys. It writes three rows. It reports two players. The total of the jersey numbers is unchanged. Every check based on those totals can pass.

{{roster-compare}}

Compare the whole payload under each complete key. Constructing a dictionary may silently discard duplicate keys, so compare lengths before trusting the resulting map. In this exercise the export order carries no meaning. A shuffled set of complete documents should pass.

### Try the opposite rule

What if the output is a ranked lineup? Then the sequence is a business fact. Add a rank field with its own constraints or compare ordered lists. An agent should be able to tell you precisely which change in the requirement invalidated the original test.

## Storage choices | Decide who owns a fact

A storage design starts with authority. Suppose the jersey is edited through a league administration system backed by PostgreSQL. A JSON export feeds a local report and a browser holds a roster for five minutes. All three media can answer a question, but only one accepts a correction.

| Location | Role in this design |
| --- | --- |
| PostgreSQL | Accept the edit and assign a new revision. |
| Export file | Explain what the roster contained at a known point. |
| Browser | Show an allowed view and indicate when it was fetched. |

Ask a coding agent to trace one corrected value through these locations. For each copy, write down the event or request that refreshes it. A five-minute timer bounds when a client tries again. It cannot promise successful delivery during an outage.

> Review point | If a second writer appears, stop and choose how the two systems will agree on conflicting changes.

## Storage choices | Translate the operation

A common method name helps a caller express intent. It can also hide a material difference between two stores. Consider the promise “create this address exactly once if it is free.”

| Medium | Candidate enforcement |
| --- | --- |
| Relational | Insert under a complete unique key. |
| Document | Use the driver's create-only primitive. |
| Filesystem | Claim the path with exclusive creation on a supported filesystem. |
| Object store | Require an absent object generation on the write. |

A separate read followed by an unconditional write has a gap. Two callers can both observe absence before either saves its value. Put the condition at the point that decides the write.

An exclusive open still leaves questions about incomplete content after a process crash. Ask how readers tell a finished upload from partial output and what happens during recovery. The table suggests mechanisms. Verify the chosen adapter's behavior with its actual driver.

## Storage choices | Compare write outcomes

An API can return the same error text for very different states. A process can know a write failed before sending it. It can also lose the response after the database commits. The second case needs reconciliation.

@ Request / Create A/0 > Store / Commit > Network / Reply lost

Repeating a guarded create may now report a duplicate. That result proves someone owns the address. It does not tell you whether the original request succeeded.

### Make retries observable

Associate a durable operation ID with the intended write and retain a way to compare its meaning. A repeated ID with different input is a conflict. A matching request can return the recorded result if the caller still has access.

> Test to request | Let the store commit once and drop the first reply. Repeat the request. Show the stored value, operation record and number of notifications. Explain what the application does if the operation history is unavailable.

## Storage choices | Require the revision you read

Two editors see jersey 12. One sets it to 14 while the other sets it to 17. If the product requires review of a stale edit, include a revision in the condition that guards the change.

```sql
UPDATE membership_revision
SET jersey = 14, revision = revision + 1
WHERE league = 'L' AND season = 2026
  AND team = 'A' AND number = 0
  AND revision = 7
```

This sketch assumes an extended table with a revision column. It is deliberately separate from the introductory roster table. A real application binds values as parameters.

A single affected row is the successful path. Zero can mean a missing row, a conflicting revision or a scope restriction. Recheck through an authorized read when the distinction matters. Never treat a supplied timestamp as a reliable ordering device without understanding the clock and precision behind it.

## Storage choices | Decide what deletion means

An administrator removes a player from a roster. The public screen should immediately stop listing the membership. A historical result may still need to show who played an earlier match. One call to `delete` cannot answer both questions until you define the views.

A hard deletion removes the authoritative row. A soft deletion keeps a marker and requires every active-membership query to honor it. A separate history may record just the facts needed for the earlier result.

| Test | Expected result under this policy |
| --- | --- |
| Current roster | A/0 is absent. B/0 remains. |
| Authorized match history | Earlier participation remains visible. |
| Delayed import | An older export cannot revive A/0. |

Give the agent a late-arriving update as a counterexample. If the deletion marker expires before all copies can catch up, design a reconciliation rule for that interval. Include the team's retention requirements in the decision.

## Reading data | Protect a warm cache

A cache hit can skip expensive work. It must still respect today's access decision. The roster example receives an already determined set of permitted teams. It checks the scope before touching the cache.

{{roster-view}}

The helper serves one integer and assumes every permitted reader sees the same jersey for a given membership. Its cache lives only for one demonstration. It has no freshness policy.

A real application may have private and public views of the same member. Include the relevant view and visibility scope in the slot. On logout, prevent earlier responses from filling a new session. For revocation, force a fresh decision before returning any cached data. Adding a user ID to a slot alone does not handle changed rights for that user.

## Reading data | Invalidate a family of answers

Changing one jersey can affect an individual entry, the roster sorted by jersey and a report of unused numbers. An agent that deletes only the entry's cached value may leave two believable but stale answers.

| Derived answer | Dependency |
| --- | --- |
| Member detail | Full membership key and allowed view |
| Team page | Team, sort order, page and revision |
| Available numbers | Occupied numbers across that team |

A simple strategy gives the team a revision that changes with any roster edit. Include that revision when caching lists. Older pages then become unreachable and can expire. The tradeoff is a lower hit rate for unaffected pages.

### Check the bad ordering

Start a list read. Commit the jersey change and publish the new revision. Deliver the old read last. Verify that its response cannot populate a slot under the new revision. Use a controlled pause in the test so that the ordering is reproducible.

## Reading data | Make a page reproducible

A roster with two people wearing number 12 in different teams creates a tie. A query ordered only by jersey leaves the order of those rows undecided. If page one ends on 12, a filter of “greater than 12” can skip another match.

Choose a complete ordering for the query's scope. For one season in one league, sorting by jersey, team and local number distinguishes the three memberships. A cursor must carry all three values or refer to equivalent server state.

```text
(12, A, 0)  (12, B, 1)  (31, B, 0)
```

With one result per page, the next row after the first tuple must be the second 12.

If rows change during a scan, a stable order alone cannot preserve a snapshot. Use a fixed snapshot when required or state how consumers handle movement and repeats. Bind a cursor to its filters and authorized scope. Test a page size of one, then try the same cursor under different team permissions.


## Reading data | Budget the graph traversal

A request for a team's roster asks for membership numbers, jerseys and player display names. The names live on players. A straightforward resolver can issue one query for the roster and another query for every person.

For a page of 50 memberships, that is up to 51 reads at the application-to-store boundary. First collect distinct player keys, then use a permitted bulk read if the adapter supports one. Limit the batch size and rebuild the response in membership order. A player omitted by policy cannot simply shift the other names up one position.

@ Memberships / A/0, B/0, B/1 > Players / p8, p9 > Results / p8, p8, p9

> Brief for an agent | Return the same ordered records before and after batching. Supply a missing player in the middle, repeat a player key and record how many store calls each query makes. Include the rule used for unavailable names.

## Reading data | Keep the public view small

The membership record contains a player ID that can link multiple teams. An anonymous spectator needs a jersey number. Returning the stored document gives every consumer a copy of that link and a reason to start depending on it.

```json
{"jersey": 12}
```

Build the response by naming allowed fields. If a private note appears in tomorrow's schema, an allowlist keeps it out of today's endpoint. A copy followed by deletion of known private fields has the opposite default.

### One rule, two protocols

A REST route can return the view directly. A GraphQL resolver can expose the field through a type defined for that audience. Both must obtain the same access decision before reading protected data. Ask the agent to add a harmless synthetic field to the underlying fixture and compare exact response keys for both routes. Include the error path and any client-side store in that check.

## Reading data | Explain a missing result

“Missing” could mean an empty slot, a revoked permission, a stale replica or a failed connection. A caller may deliberately collapse some outcomes to avoid revealing that a record exists. The application still needs enough information to choose what happens next.

| Internal outcome | Example decision |
| --- | --- |
| Absent | Display an empty slot. |
| Denied | Clear prior content. Apply the public disclosure policy. |
| Unavailable | Offer a bounded retry and label any permitted stale view. |
| Invalid data | Stop the conversion and record a safe diagnostic. |

Give the agent four fixtures with the same requested key. Ask it to show both the outward response and the internal action. A connection error that gets cached as “absent” can make a valid record disappear long after the connection recovers.

Use stable error categories and a correlation ID in diagnostics. Raw requests and stored documents can contain fields the operator should never see.

## Selecting components | Start with a decision

A coding model can generate a plausible implementation with too many dependencies if the task starts with a shopping list. State the behavior first. Then look for the smallest set of components that can establish it.

| Requirement | First place to look |
| --- | --- |
| Agree on the full address | Types and the portable Item profile |
| Reject an invalid document | Validation plus your domain rules |
| Translate data between stores | Bridge, codecs and the actual storage adapters |
| Guard an operation | Library policy or an application service with explicit access checks |
| Compare the business result | Contracts and conformance fixtures |

Several pieces of the roster demonstration need no framework at all. The SQLite unique key is a good example. Introduce a shared representation where a second system has to preserve the same identity. Ask the agent to name the burden each new dependency removes and what the application will still own.

## Selecting components | Read the six files

A Fjell component guide gives an agent several entry points. Start with a single package. Keep its version or source revision beside the question as you move between files.

| File | What to take from it |
| --- | --- |
| `AGENTS.md` | Purpose, first check and where to stop |
| `FJELL_AGENT.json` | Exact package context, boundaries, evidence and related IDs |
| `agent/api.md` | Named symbols and pointers to declarations and tests |
| `agent/use.md` | Integration choices and a prompt to adapt |
| `agent/verify.md` | Prerequisites and proposed checks |
| `agent/SKILL.md` | A task sequence for a coding tool |

Some earlier releases predate these files. Use the companion guide for the matching version and verify it against the package in front of you. A tool may never discover a dependency's Markdown by itself. Tell it which document to read and what decision you expect back.

## Selecting components | Read a claim against its source

The machine-readable file separates the distribution being described from a revision that supplies an example. The two can legitimately differ after a documentation release. Neither is a substitute for checking what the application actually loads.

```text
distribution.version       package under review
evidence.referenceVersion   version of the example
evidence.revision           exact source commit
evidence.path               example or test file
```

Ask the agent to open the cited file at the specified revision, find the relevant assertion and restate it without adding any guarantees. A memory store test of duplicate creation describes that store. It says nothing about how a remote service arbitrates simultaneous requests.

> A useful answer | “This source test covers two sequential writes to the same key. I found no overlapping requests in it. I would keep that test and add a two-writer check against the selected adapter.” A specific limit gives you the next task.

## Selecting components | Pick a language deliberately

Equivalent field names make examples easier to compare. The installations and failure modes can still differ. Start with one implementation and use another as an independent reader when the data actually crosses that boundary.

| Stack | Ask for this evidence |
| --- | --- |
| TypeScript | Installed npm version, public exports and a checked runtime input |
| Python | Selected interpreter, distribution metadata and source pin where applicable |
| Rust | Cargo package source, active features, compiler and locked revision |

A published npm package, a source preview and an application example have different support expectations. A release number copied from one language cannot identify the corresponding implementation in another.

### Try a comparison

Have one reader return B/0 as 900 and another reject a text ID in the numeric contract. Compare the parsed values and error meaning. Error strings and object property order need only agree if you have explicitly made them part of the external contract.

## Selecting components | Limit the agent's context

The agent needs the files that affect its decision. For the roster transfer, give it the key definition, one membership example, the transfer rule and the store's conflict test. Defer the browser project until the problem reaches the browser.

A local tool can follow project paths after you authorize read access. A chat session without the checkout needs relevant excerpts. Include the source revision and the command output beside each excerpt so the reader can tell a run from an illustration.

> Paste into ChatGPT | Given this membership key, transfer rule and two store outcomes, find a case where the player is correct but the team is wrong. Predict which assertion would fail. List any fact you had to assume. If a file is missing, name it and stop short of describing its behavior.

Remove service addresses, customer data and tokens from the material you share. An invented membership can expose the same logical mistake.

## Selecting components | Use the local guide reader

The `fjellgrunn/agent-guides` repository is a searchable companion to the per-package files. In a trusted checkout, use Python 3.11 or later. The commands below read local files and need no model account.

```sh
python3 guide.py list --language python --query item
python3 guide.py read python-types --section api
python3 guide.py prompt python-types
```

The first command narrows the field. The second points to source definitions. The third prints a proposed request that you can edit before you give it to a model. A prompt cannot tell whether your installed code matches its source.

If your coding client supports a local MCP connection, the same reader offers `find_fjell` and `read_fjell`. A client can retrieve one section without adding every repository to its context. The guide server has no tool for editing an application or running a migration. Keep those permissions separate.


## Working with agents | Write a brief that can fail

“Move the roster to documents” gives the model a destination and leaves most engineering decisions open. A more useful brief states which information must survive and what evidence would make you reject the work.

> Task for Claude Code | In a disposable copy, read `examples/roster.py`. Add one local test for two teams with the same name in different leagues. Keep player references independent. First show a failing implementation that omits the league from the address. Then show the smallest fix. Limit edits to the exercise. Return the changed lines, commands and observed results.

Why include the wrong implementation? With just one league in the fixture, a map indexed by season, team and number can pass every lookup. A second league forces the missing dimension into view.

Use a separate copy for the deliberately broken code. The final diff should retain the new test and the repair. Verify that the test still fails if you remove only the repair.

## Working with agents | Review the proposed test

A proposed test inserts A/0, reads A/0 and confirms the jersey. It proves a round trip for one input. It would also pass if the reader always returned the last record written.

Try this sequence before accepting the test.

| Step | Action | Result to check |
| --- | --- | --- |
| 1 | Save A/0 | 12 persists |
| 2 | Save B/0 | 31 persists |
| 3 | Read A/0 again | Still 12 |
| 4 | Read B/0 as A only | Denied |
| 5 | Read allowed B/0 | Still 31 |

Run the sequence again with the order of writes reversed. This catches an index that keeps only the first occurrence as well as one that keeps only the last.

Ask for the actual assertion on the third step. Checking a value kept in a local variable from step one would never exercise the reader.

## Working with agents | Distinguish an example from proof

A model may know how an operation is usually implemented. That knowledge helps design an experiment. It cannot report the result of an experiment it has never run.

### Collect three statements

First, state a prediction. “One of the two concurrent creates succeeds.” Second, identify the evidence. “The test released two independent writers together against this version of this driver.” Third, state the observation. “One succeeded, one reported a conflict and the stored value matched the winner.”

A single-connection mock might force the same sequence every time. That can be useful for testing error translation. It leaves the behavior of independent writers unresolved.

> Review in a fresh chat | Read these command transcripts and the adapter test. List the strongest claim each result supports. Identify the first claim in the proposed release note that goes beyond the evidence. Tell me which test would close that gap.

## Working with agents | Handle a disagreement

Suppose an issue says that duplicate creates overwrite the first value. The guide requires rejection. The installed adapter returns an error. Which statement should the integration rely on?

Start with version and scope. The issue may describe an earlier release. The guide may describe a desired application outcome. The error may come from a validation step before the adapter sees the request. Each statement can be accurate in its own context.

### Narrow the experiment

Create one valid membership. Change only the jersey on the second valid request to the same key. Verify where it failed and read the original back from the authority. Check for unexpected side effects on the second attempt.

Return a short record of the dependency version, inputs, attempted operation, observed error category and value after the failure. If the required guarantee still lacks evidence, leave that integration unapproved and use the small example as a regression case.

## Migration | Rehearse on a bounded export

A real transfer has a time dimension. A long-running scan can pick up a mix of old and new records. Before asking an agent to implement a copier, decide which point in time the export is supposed to describe.

For an initial rehearsal, make a fixed synthetic export with a complete key, revision and payload for each entry. Include one duplicate and one unknown parent kind in a separate invalid file. Keep the source unchanged and use an empty disposable destination.

@ Source / Fixed export > Stage / Validate keys > Compare / Read back

Record which input produced each accepted destination record. For a rejected row, retain a safe reason and a source position so you can reproduce it locally. A skipped row should be visible in the final counts.

> Acceptance rule | Every input has exactly one disposition. Every accepted record has the expected key and content. No rejected record appears in the destination.

## Migration | Resume after interruption

Assume the copier commits a batch of documents and crashes before it records the next input position. A restart replays the batch. Overwriting every existing document would erase a legitimate change made after the original import.

Use the source's stable item ID and revision, together with a durable import record where available. Classify a collision before deciding what to do.

| Existing destination | Possible action |
| --- | --- |
| Same source revision and same content | Record an already completed import. |
| Newer destination revision | Preserve it and report a conflict. |
| Same revision and different content | Stop that key for investigation. |

Such comparisons require revisions with a defined relationship. Two unrelated clocks do not supply one.

Have the agent force the interruption immediately after commit. Compare a clean run with the resumed one. Include operation records and notifications in the comparison so that repeated effects cannot hide behind a correct final value.

## Migration | Compare the answers users see

A migration can preserve individual records yet change which players appear on a screen. For example, one store might treat a missing deletion time differently from an explicit null. A filter for active memberships can then select a different set.

Keep a small suite of business questions alongside the conversion tests. Apply each question to a fixed source snapshot and to the reconstructed destination.

| Question | Comparison |
| --- | --- |
| Which players can A see? | Exact permitted IDs and display fields |
| Who wears 12? | Both memberships, each under its own team |
| Which team is missing? | Same absence and disclosure policy |
| Does page two repeat page one? | Ordered sequence across the boundary |

Fjell's contract tools can help record expected answers. Derive them from the rule or an independently reviewed fixture. If the same flawed converter generates both the expected and actual results, the comparison cannot find its own mistake.

## Migration | Plan a reversible handoff

During a comparison run, let the existing store answer requests. In an isolated environment only, send a copy of selected synthetic reads to the new store. Compare the approved responses after accounting for any documented replication delay.

A reversible read switch is relatively simple while the original store remains authoritative and current. Once writes go only to the destination, a switch back could lose them. Decide how to capture and reconcile those changes before allowing the first such write.

### Rehearse the decision

Have the agent produce a runbook for a disposable environment. Include the last consistent source position, a read comparison, the point at which the switch stops being reversible and who can authorize it. Inject a failed comparison and verify that the old reader still serves the expected result.

A successful rehearsal answers a technical question. It grants no permission to move customer records or change a live service.

## Field exercise | Design a second reader

Extend the roster exercise with a read-only list of players for one league and season. A player who belongs to two teams should appear once, with each team and jersey preserved as a separate membership. Limit the input to memberships the caller may see.

### Predict the answer

For both teams, p8 has A/12 and B/31. Player p9 has B/12. For an A-only reader, p8 has just A/12. Neither p9 nor the existence of a second jersey for p8 belongs in that result.

> Hand this to an agent | Implement the projection over the decoded rows. Test both scopes, a shuffled input and an empty season. Prove the result is independent of the order of the input. Keep the stored documents unchanged. Explain which key groups people and which key distinguishes memberships.

The grouping key, storage key and access decision answer three different questions. Once you can state each one and test the differences, you can ask another implementation to produce the same view.


## Worked answer | Filter before grouping

The first decision is which rows the reader may use. Grouping by player first could let B's data ride along when a second step selects the group containing A. Instead, filter individual memberships before creating the groups.

{{roster-solution}}

Run `python3 examples/roster_answer.py` from the checkout. The test visits all six input orders and uses a second league to check the scope. It assumes the caller already has permission to see the selected player IDs. For an anonymous audience, choose an approved display identifier instead.

> Review the answer | The roster's keys distinguish memberships. The player reference groups them. The policy limits what each group can contain. None of those jobs requires changing a stored document.
