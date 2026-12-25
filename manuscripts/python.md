## At the desk | Which number is correct?

At the final whistle Mina Solberg wore number seven. The kit manager issues her a new shirt in June. An hour later the office gets two calls. A coach wants a team sheet for next weekend. A reporter wants to check the numbers in a photograph of the match.

! pressbox | Two blank reports and binoculars sit in the press box overlooking a match. | The question “what is her number?” leaves out the most useful part. When did she wear it?

The coach should see seventeen. The reporter should still see seven. Neither answer should change the shirt worn by Eli Nord on the opposing side.

This book develops a Python office program with a working roster and two closed editions. We will answer both callers, reject a late correction and publish a separate match review that a Vue application can read. The final challenge is to explain exactly why the two sevens in the photograph survived.

## At the desk | Open a practice office

Use Python 3.11 to 3.14 and Git. Start in a fresh directory. These commands use a POSIX shell. On Windows, activate the virtual environment through its Scripts directory.

```sh
git clone --branch v0.1.0 --depth 1 \
  https://github.com/fjellgrunn/books.git
cd books/examples/python
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
python office.py
```

The Fjell packages come from pinned Git revisions. DuckDB needs a native driver. The program connects to an in-memory database, uses 27 synthetic Items and leaves no database file behind.

```text
Harbor 17 | Summit 7 | match 7 | goals 3
```

Keep assertions enabled for these exercises. In a deployed application, perform all access and validation checks explicitly. Python can remove assertions when optimization is enabled.

## Model | Start with a closed set

{{office}}

The domain is a model of the Cup competition. The codec binds that model to a storage scope named `cup`. The application chooses the scope. A file arriving from another source cannot decide which tenant it belongs to.

The first read decodes the records. The snapshot step verifies domain constraints and checks relationships across the collection. This is where a dangling player reference or a duplicate composite key should stop an import.

@ File / 27 Items > Codec / Closed set > Desk / Working copy

The memory store is our editable desk. Keeping the original set lets us answer questions about the day of the match. With a live external database you would also need a way to obtain a consistent export while other users continue to work.

## Model | Two local zeroes

{{roster}}

The helper `season` creates a team key, then calls `child` with kind season and string identifier 2026. The next call to `child` derives a registration key with two ancestors. Asking the key to construct the path saves us from manually reversing the locations.

| Selection | Fully qualified meaning |
| --- | --- |
| zero | Registration 0, 2026 season, Harbor |
| other | Registration 0, 2026 season, Summit |

The keys differ even though the player positions and shirts happen to match. Comparing just a shirt and a local identifier could silently join a Harbor record to a Summit player.

## Reading | Walk one roster

{{page}}

The small roster fits in a single default read. To rehearse paging, take two records, skip two and take the next two. The concatenated list must exactly reproduce the original list. Each returned key must also point directly to the requested season.

This memory implementation orders siblings by key token. In the exercise the shirts arrive as 7, 1, 9 and 4. If the coach wants numerical shirt order, sort explicitly for that presentation. Sorting individual pages can leave the overall list out of order.

> Moving rosters | A player inserted between offset reads may cause a skip or repeat. Read a frozen edition for a publication job, or use the consistency and cursor facilities of your live store.

## Reading | Offer a small card

{{public}}

The helper `require` rejects a missing Item and also checks that the result carries the requested key. At a storage boundary, finding a row with the right shape can be much easier than proving it came from the right place.

The roster view exposes just the two fields needed for a team sheet. Its envelope retains a full key and a view name. Anyone receiving that envelope can see the owning team and season. Treat the identifiers as part of the disclosure decision.

> One more field | Imagine a physio adding a return-to-play date. The roster view should remain unchanged. If a coach needs that date, give the coach a separately authorized view and test it with a real example.

## Reading | Follow a player

{{linked}}

The registration owns the shirt and points to player p7. The player holds the name. Following the reference lets the office show Mina’s name without copying it into every season.

It also creates a cost. Four roster rows and one player lookup per row could mean five requests to a remote backend. Eight teams with long histories make a very different workload from this local exercise.

### A bounded alternative

Read one authorized page. Collect distinct player keys. Ask a backend that supports batching for those profiles, then rebuild the display in registration order. Define the response to a missing or restricted profile before implementing the join. An empty name, a withheld row and a failed publication represent different editorial choices.

## Editing | Name the permission

{{edit.py}}

This practice grant covers one season of one club. The function refuses another club and another year before assembling a candidate. The field list admits only the shirt. The fixture uses a fixed timestamp to make this single correction reproducible.

A real service should derive the grant from the authenticated caller, load the current Item and check permission at the point of change. Make ownership immutable in a shirt edit. A transfer needs different evidence, different permissions and an explicit decision about previous appearances.

## Editing | Ask for the impossible

{{shirt}}

Registration zero is valid. Shirt zero is outside the allowed range of 1 through 99. Each constraint belongs to a different field, even when the underlying values look similar.

The last case is especially useful in Python. A boolean passes `isinstance(True, int)`. Treating it as a shirt would let a form checkbox turn into number one. The domain rejects it. The loop then confirms that the previously observed registration still exists unchanged.

> Repeat the test | Add 1 and 99 to a separate success case. Predict whether either number is already taken. Validating the field range alone cannot guarantee team-wide uniqueness.

## Editing | Two forms arrive

{{stale}}

Two office workers opened the same form. One proposed seventeen and another proposed nineteen. The desk compares the complete expected Item with the stored value while holding its lock. The second worker still expects seven. The discrepancy raises `Conflict`.

@ Original / 7 > First save / 17 > Late save / Conflict

Reread after a conflict. Show the new value and invite a deliberate decision. Retrying the second replacement with a freshly fetched expectation would discard the first worker’s decision without telling either person.

This exercise is sequential. It reproduces the stale observation precisely, without depending on how the operating system schedules two threads.

## Reports | Freeze two editions

{{editions}}

The first capture uses the untouched collection. The second rereads the same keys after our single edit. No insertions or removals occur in this exercise. If the roster can change membership, take an authoritative export that includes those changes.

Each capture publishes an edition header and its complete set of rows in one transaction. The two editions have separate names. A reader can request either one and repeat the question later during the life of the connection.

> Make it durable | This in-memory database vanishes at close. For an archive, choose an application-owned file, secure its access, test backups and verify a reopened copy before relying on it.

## Reports | Keep history closed

{{twice}}

Here is a surprisingly useful failure test. Try to publish the new roster under the old edition name. A successful write would make yesterday’s report tell a different story. The program insists on a duplicate error.

The verification step rereads the rows and checks the count, checksums, identities and relationships. Next the example compares each original key across editions. Only Harbor’s registration zero should differ. Merely counting to 27 twice would miss two players exchanging shirts.

> Who supplied this file? | A checksum helps detect accidental changes. Someone able to rewrite the archive could also recompute a checksum. Protect the publishing path and verify the source before accepting a transferred report.

## Reports | Answer both callers

{{scores}}

The appearance records the shirt worn in match m42. It also references the registration. That link lets us answer who played while the local shirt field preserves what a camera saw. Following the link to fetch the current shirt would give the reporter the wrong answer.

DuckDB sums the integer goal field for appearances of this one match. Three is the combined total. To obtain a score for each team you must associate each appearance with its side.

### A counting rule

Every captured appearance contributes to this total, even one with a deletion timestamp. Decide which records count before capture. The practice set contains only the intended appearances.

## Application | Become the scorekeeper

Try a separate application with the same match. Start a new terminal in an empty directory. Create a fresh environment because this exercise includes Streamlit.

```sh
git clone --branch v0.1.0 --depth 1 \
  https://github.com/fjellgrunn/example-matchday.git
cd example-matchday
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python matchday.py --check
python -m streamlit run office.py \
  --server.address 127.0.0.1
```

Choose Mina Solberg. The referee has ruled out her goal. Set Goals to zero and save. Compare the two results, then download `match-42.json`. The first version should still say 2–1. The ruling changes the second to 1–1.

> A practice role | Turn off Referee controls and try to edit again. The toggle simulates a grant for this single session. Anyone who can use this screen can also turn it back on. Keep it local.

## Application | Open the scoreboard

In a second terminal, start at the root of `example-matchday`. Use Node.js 22.14+ or 24. The browser project uses Vue.

```sh
cd web
npm ci
npm run dev
```

Open the local URL printed by Vite. Use Open report to choose the downloaded file. Switch between At the whistle and After review. Select Eli Nord, then Mina Solberg.

| Trace | Eli | Mina |
| --- | --- | --- |
| Appearance | 3 | 0 |
| Registration | 0 at Summit | 0 at Harbor |
| Player | p11 | p7 |

The reader checks both editions before displaying them. The file contains six public appearance cards per edition. A separate approved lineup supplies the names. The browser keeps the uploaded file in the tab.

Try a new review with a different goal count. The page includes a sample, so changing the result is a good way to prove that your file actually crossed the boundary.

## Application | Follow the handoff

A personal practice session needs no database server. The optional lab in Matchday’s README repeats the workflow with disposable local MongoDB and Redis instances. Read the isolation instructions before starting it.

@ MongoDB / Correct > DuckDB / Capture > Redis / Cache

MongoDB guards a single document replacement. DuckDB freezes each complete edition. Redis holds short-lived copies under separate edition namespaces. A cache miss goes back to the selected edition. It must never quietly fetch the latest live result for a historical question.

### Your next experiment

Print the two team sheets. Mark every value that comes from the working desk in one color and every match fact in another. Now imagine the club changes its name. Should an old match show the old name, the current name, or both?

Decide that with the reporter before writing the join. A reference identifies a team. Preserving its name as printed on a particular day requires a versioned source or a recorded fact.
