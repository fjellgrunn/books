## Keys | What is an Item?

An Item is a record with a key, timestamps and your data. Fjell uses the key to identify the same record in a table, a document or an API response.

| Account | Entry | Cents |
| --- | --- | --- |
| A | 0 | 1250 |
| B | 0 | 900 |

To read 1250, ask for entry 0 in account A. Asking for entry 0 alone matches both rows.

### Two kinds of Item

A `PItem` has its own key. Account A has the type `account` and the ID `A`.

A `CItem` needs its parent's key as well. Entry 0 belongs to an account. Change the account and you select a different entry.

@ Account / A > Entry / 0 > Cents / 1250

> When this helps | Use a shared key when multiple parts of your app must agree on which record to read. For one table and one reader, a database constraint may be enough.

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
git clone -b v0.2.0 https://github.com/fjellgrunn/books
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
