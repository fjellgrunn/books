## The problem | Two sevens

The match official crosses out a goal next to the number seven. On one team sheet, seven is Mina Solberg of Harbor. On the other, seven is Eli Nord of Summit. A volunteer opens a laptop, finds a row headed “Registration 0” and hesitates. Both teams have one of those, too.

! players | Two footballers in different jerseys walk toward a mountain pitch. | A jersey helps the crowd follow the match. It would make a terrible permanent address for a player.

What exactly did the official correct? Mina still belongs to Harbor’s 2026 squad. She still wore seven that afternoon. She still played. Only the number of goals credited to one appearance changed.

Before choosing a database, give that appearance a name you could use at the match desk, in the archive and on a phone. Decide which facts belong to it. Then decide which other records a reader may follow from it.

> A test for the design | Can the volunteer remove Mina’s goal without touching Eli, either registration or the original result?

## Vocabulary | Three useful nouns

An Item is the record you hand from one operation to another. It carries an identity, the fields defined by the domain and information about its lifecycle. A complete portable Item can also carry references to other Items.

A primary Item, or PItem, can be addressed by its own kind and identifier in a given scope. A player fits. A player who transfers to a different club remains the same player.

A contained Item, or CItem, needs its parent path as well. The 2026 season at Harbor is different from the 2026 season at Summit. A registration belongs to exactly one of those seasons.

| Concept | Question it answers |
| --- | --- |
| Item | What is the unit I am reading or changing? |
| PItem | Can I identify it without naming an owner? |
| CItem | Which owner makes this local identifier meaningful? |

These are modeling terms. Look for a generic Item and a primary or composite key in the language API. You need no extra inheritance hierarchy to express containment.

## Mechanics | Read the address aloud

Read the key below from the record outwards. Registration zero, in season 2026, at Harbor. Each location is one step towards the root. The leaf has a primary value called `pk`. Locations carry the local values of ancestors in `lk`.

```json
{
  "kt": "registration",
  "pk": 0,
  "loc": [
    {"kt": "season", "lk": "2026"},
    {"kt": "team", "lk": "harbor"}
  ]
}
```

A route on the web often starts at the root. The key stored in the application begins at the leaf. A conversion between them has to reverse the order once.

The Cup profile makes the season a string and the registration an integer. Treating both as numbers would change the contract. A truthiness check would throw away zero altogether.

> Try the substitution | Change only the last location to summit. The new key must reach Eli’s registration, even with the same local number and season.

## Relationships | Belongs to, points to

Two short walks explain most of the model. In the first, walk upwards until the local number is fully specified.

@ Registration / 0 > Season / 2026 > Team / Harbor

In the second, start at an appearance in match 42. Its parent is the match. Its registration link gives you the precise season in which the player represented a club. The registration points to the player.

@ Appearance / 0 in match 42 > Registration / 0 at Harbor > Player / p7

Removing an independent reference from the response might be required by a permission rule. Removing an ancestor from a contained key would make its identity incomplete. If the caller cannot see the owner, use a separate public identifier or withhold the record.

An appearance can capture the shirt worn that day. Reading today’s shirt through a perfectly valid reference would answer a different question.

> Design exercise | A player joins Summit in July. Which record do you add? Create a Summit registration. Leave the June appearance attached to the earlier Harbor registration.

## The laboratory | Follow all 27 records

The example called `crossing.py` uses a small, complete competition. It contains two clubs, two seasons, eight players, eight registrations, one match and six appearances. Count them before you look at the storage layout.

Start in a fresh Python 3.11 to 3.14 environment with Git available. The program uses an in-memory SQLite database.

```sh
git clone --branch v0.1.0 --depth 1 \
  https://github.com/fjellgrunn/books.git
cd books/examples/python
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python crossing.py
```

```output
27 Items | 8 SQL registrations | 2 seasons | Mina Solberg
```

We give the roster a relational representation, rebuild a document per season inside a JSON bundle and reopen it. Each time we compare the complete records by key. Finally we move a registration under a different season without altering a single Item. Watch which check catches the mistake.

## Relational storage | A row with an owner

Each registration needs a unique local identifier within its club season. Express it with a primary key across three columns. Require the owner and the referenced player to exist.

{{ddl}}

The script uses SQLite. In PostgreSQL the same constraints can express this identity. Choose a suitable integer width, a deliberate timestamp representation and matching text comparison rules for the actual deployment.

The exercise keeps event metadata together as JSON and normalizes the fields we want to query. The other kinds remain in the source collection. A real migration must account for every authoritative field, including any history the destination needs.

## Reconstruction | Read a row backwards

Ordinary SQL makes a result look flat. The application still knows which columns form one address. Start at the club, create the season key, then let each child prepend its immediate parent.

{{inflate}}

Read the last line twice. The player gets a primary key of its own. The player column is a foreign key in SQL and becomes a reference in the Item. Appending the player to the registration’s location list would give it a different owner chain.

The program restores the events, dates, shirt and position, then checks the reconstructed set. This is where a database default can cause trouble. If the new schema silently replaces a missing end date with today, a valid-looking row may now describe a player who has left.

> Inspect the diff | Compare records by complete key and all persisted fields. A matching count of eight registrations would miss a swapped player or a changed date.

## Document storage | The second owner

The document version keeps a season and its members together. That makes a roster cheap to read in a single fetch. The registration also carries its own complete key. We now have two statements about ownership, one in the envelope and one in the child.

{{ownercheck}}

The negative test moves a record from Harbor’s members array to Summit’s. Both seasons still exist. Every link still resolves. The set of Items is unchanged. Only the check against the enclosing season can catch the error.

A database with document size limits might store the members separately. Keep the same check wherever the application maps a path, partition or grouping back to an Item.

## Files and objects | What a path can promise

On a filesystem, an application might write one Item per file and spread the files across shards. An object store can make a prefix look like a directory. Neither choice puts a foreign key on the parent.

| Medium | Before replacing a record |
| --- | --- |
| Private directory | Check the full key, locking assumptions and atomic replacement behavior. |
| Object storage | Read the expected generation and make the write conditional on that generation. |
| Document store | Use the precondition or transaction supported by the chosen adapter. |
| Relational row | Check the expected revision in the same operation as the update. |

Keep the physical address private. A shard prefix, version number or bucket name can change without the player changing identity.

> Before a move | Retain the old reader until the new one can reopen a fixture from the old layout. Verify a nested zero and its owner. A shared Item model alone cannot locate an old file.

## Operations | What does create mean?

Imagine an official submitting a correction twice because the connection dropped. A create-only operation can refuse the second attempt. It cannot tell the caller whether the first attempt succeeded or someone else already owned that key.

| Intent | Evidence before proceeding |
| --- | --- |
| Create | The address is free at the moment of insertion. |
| Read | This caller can see this Item in this scope. |
| Replace | The observed revision still matches. |
| Remove | The caller may delete this exact revision and the dependent-record policy is satisfied. |

After an uncertain write, read the authoritative record. If the same operation can be identified and its effect verified, finish the receipt. If the content conflicts, preserve it and return a conflict for review.

An upsert is appropriate when the application intentionally accepts either state and has decided who wins. A retry by itself supplies no such decision.

## Copies | The cheapest wrong answer

A screen asks for registration zero. A lookup under the number alone returns a perfectly plausible shirt and position. Both number sevens in our Cup play forward. A visual check could pass for months.

Use the complete identity within a trusted scope. Separate projections and callers with different permissions. For a historical report, include the edition. An explicit key can be longer than the record it protects.

@ Lookup / Scope and view > Address / Complete key > Result / One edition

Cache a result only while its meaning is stable. A successful correction might invalidate the live scoreboard. It should leave the original final-whistle edition intact. An expired Redis key merely means that a copy is missing.

> Race two reads | Ask for Harbor and immediately switch to Summit. Have the older reply arrive last. Discard it. A correct cache key alone cannot decide what the user is looking at now.

## Public interfaces | A smaller promise

A roster view exposes a key, a view name and a small set of fields. Here is the part that a player card displays.

```json
{
  "shirt": 7,
  "position": "Forward"
}
```

Those two values cannot reconstruct a registration. Where would the player reference, start date and edit history come from? Treat the view as a read contract. Accept a narrow change request for the fields that an authorized editor may change.

The server reads the complete Item, checks the grant and the version the editor saw, validates the proposed change and commits conditionally. It can then produce a new view.

A REST route names the resource in the URL. A graph selection can ask for a registration and related player in one request. Both need the same owner checks. Decide how much work a graph is allowed to perform before following any links.

## Questions | Who scored?

A query for the scorer starts at a specific game. The following lines run against the reconstructed collection. The links answer a historical question even if the player’s current club changes.

{{goal}}

This program has a small, authorized snapshot. A service running the same walk for six thousand appearances should collect distinct registration keys, check the scope of each edge and batch the reads. Measure the resulting number of operations.

A useful migration test asks for the winner as well as the scorer. At the whistle, Harbor leads two goals to one. After a review removes Mina’s goal, the answer is a draw. Both answers belong in a system that records when the official decision became known.

> A harder check | Compare two implementations at the same match date and the same knowledge date. Otherwise two correct queries can appear to disagree.

## Movement | A handoff you can undo

Moving data starts with a question about authority. During the handoff, who may still edit the original? If the answer is everyone, choose a consistent read point and account for changes that arrive later.

@ Inspect / Plan by key > Copy / Keep a receipt > Reopen / Verify answers

A useful plan distinguishes absent records, identical records and conflicting records. Insert the absent ones. Leave identical ones alone. Stop on a conflict until the owner determines which fact should prevail.

Before cutover, read through the destination’s public interface. Compare both the stored Items and a meaningful business answer. Confirm that a denied caller still sees nothing.

Rollback has the same problem in reverse. A receipt can identify the rows a transfer created. If another editor has since changed one, deleting it would erase work outside the transfer. Recheck each expected revision and escalate conflicts.

## Judgment | When to reach for Fjell

Use the smallest part of the model that pays for itself. If a single table and a single process already express every rule, a native query may be enough. A second language, an offline editor or a second storage layout can change that calculation.

| Question | A useful first experiment |
| --- | --- |
| Do two stores agree? | Round-trip a closed fixture and compare complete Items. |
| Does the screen agree? | Compare named views and one denied reference. |
| Does the answer agree? | Ask who scored before and after the ruling. |
| Can we recover? | Repeat an interrupted write and rehearse a guarded rollback. |

Give an agent the same evidence. Ask it to name the smallest fitting component, identify one unsupported guarantee and run the experiment. Fjell Navigator can help choose a starting point. The experiment earns the decision.

## Workshop | Change one fact

Try the following on a disposable copy of the fixtures. Predict the result before running the program.

### A transfer

Move Mina to Summit for the next season. The player key stays p7. Add the new season and registration. Keep the earlier appearance linked to Harbor. Extending the fixture also requires updating the expected counts and any assumptions about exactly two groups.

### A second zero

Change a registration’s numeric zero into the string “0”. The Cup domain specifies an integer. Reject it before storing. Coercing the value could quietly make two distinct inputs collide.

### A different answer

Keep all original records. Ask which current registrations wore shirt seven at the match. Now change a season shirt to seventeen and repeat. A correct match report still displays the appearance’s seven. The question determines which field should be read.

The next volume starts smaller. Five ledger records are enough to test almost every choice you just made.
