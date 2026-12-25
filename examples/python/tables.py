"""Store full documents in SQLite. Uses only the Python standard library."""

import json
import sqlite3
from contextlib import closing
from pathlib import Path

folder = Path(__file__).resolve().parents[2] / "fixtures"
items = json.loads((folder / "entries.json").read_text())
with closing(sqlite3.connect(":memory:")) as db:
    # lesson: sql-create
    db.execute("""
        CREATE TABLE entries (
            account TEXT NOT NULL,
            number INTEGER NOT NULL,
            body TEXT NOT NULL,
            PRIMARY KEY (account, number)
        ) STRICT
    """)
    # end

    def save(item):
        # lesson: sql-save
        key = item["key"]
        account = key["loc"][0]["lk"]
        db.execute(
            "INSERT INTO entries VALUES (?, ?, ?)",
            (account, key["pk"], json.dumps(item)),
        )
        # end

    entries = [
        r for r in items if r["key"]["kt"] == "entry"
    ]
    with db:
        for row in entries:
            save(row)
    try:
        with db:
            save(dict(entries[0], cents=1))
    except sqlite3.IntegrityError as error:
        assert (
            error.sqlite_errorname
            == "SQLITE_CONSTRAINT_PRIMARYKEY"
        )
    else:
        raise AssertionError("Duplicate accepted")
    # lesson: sql-select
    query = """
        SELECT body FROM entries
        WHERE account = ? AND number = ?
    """
    text = db.execute(query, ("A", 0)).fetchone()[0]
    item = json.loads(text)
    assert item["cents"] == 1250
    # end
    assert item == entries[0]
    assert (
        json.loads(
            db.execute(query, ("B", 0)).fetchone()[0]
        )
        == entries[1]
    )
    assert db.execute(query, ("A", 1)).fetchone() is None

    # lesson: sql-count
    same_id = db.execute(
        "SELECT account FROM entries WHERE number = 0 "
        "ORDER BY account"
    ).fetchall()
    assert same_id == [("A",), ("B",)]
    # end
    print("A 1250")
    print("B 900")
    print("duplicate rejected")
