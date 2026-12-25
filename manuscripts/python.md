## Start | Read an entry

Look up entry 0 in account A and then in B. The same number identifies two different amounts.

Use Git and Python 3.11 through 3.14. In a macOS or Linux terminal, run the following once. If your Quick Start environment is active, run just the last line from `examples/python`.

```sh
git clone -b v0.2.0 https://github.com/fjellgrunn/books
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
