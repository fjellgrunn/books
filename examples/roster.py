"""Compare rows, documents and a view of two teams. All data are synthetic.

Run from the books checkout with Python 3.11+. No Fjell packages or services
are required. This tiny model illustrates the mapping before choosing a driver.
"""

import json
import sqlite3
from contextlib import closing
from copy import deepcopy
from dataclasses import dataclass, replace
from pathlib import Path
from tempfile import TemporaryDirectory

AT = "2026-01-01T00:00:00.000Z"


@dataclass(frozen=True)
class Membership:
    league: str
    season: int
    team: str
    number: int  # Local membership ID. The jersey may change.
    player: str
    jersey: int


ROWS = (
    Membership("L", 2026, "A", 0, "p8", 12),
    Membership("L", 2026, "B", 0, "p8", 31),
    Membership("L", 2026, "B", 1, "p9", 12),
)


def address(row):
    # lesson: roster-address
    return {
        "kt": "membership",
        "pk": row.number,
        "loc": [
            {"kt": "team", "lk": row.team},
            {"kt": "season", "lk": row.season},
            {"kt": "league", "lk": row.league},
        ],
    }
    # end


def document(row):
    return {
        "key": address(row),
        "events": {
            "created": {"at": AT},
            "updated": {"at": AT},
            "deleted": {"at": None},
        },
        "player": {"kt": "player", "pk": row.player},
        "jersey": row.jersey,
    }


def token(key):
    # lesson: roster-token
    return json.dumps(key, sort_keys=True, separators=(",", ":"))
    # end


def decode(item):
    """Strictly decode this exercise's frozen export layout."""
    try:
        key = item["key"]
        team, season, league = key["loc"]
        row = Membership(
            league["lk"],
            season["lk"],
            team["lk"],
            key["pk"],
            item["player"]["pk"],
            item["jersey"],
        )
    except (KeyError, ValueError, TypeError) as exc:
        raise ValueError("unreadable membership") from exc
    if not all(type(s) is str and s for s in (row.player, row.league, row.team)):
        raise ValueError("invalid text field")
    for n in (row.season, row.number, row.jersey):
        if type(n) is not int or not 0 <= n <= 2**53 - 1:
            raise ValueError("invalid numeric field")
    if token(document(row)) != token(item):
        raise ValueError("unexpected kind, field, event or parent order")
    return row


def verify(got, want=ROWS):
    # lesson: roster-compare
    expected = {token(address(r)): document(r) for r in want}
    actual = {token(d["key"]): d for d in got}
    if len(got) != len(actual) or len(expected) != len(want):
        raise ValueError("duplicate address")
    if token(actual) != token(expected):
        raise ValueError("changed association")
    # end


def copy(rows, db, file):
    with db:
        db.execute("""CREATE TABLE roster (
            league TEXT NOT NULL, season INTEGER NOT NULL,
            team TEXT NOT NULL, number INTEGER NOT NULL,
            player TEXT NOT NULL, jersey INTEGER NOT NULL,
            PRIMARY KEY (league, season, team, number)
        ) STRICT""")
        db.executemany(
            "INSERT INTO roster VALUES (?,?,?,?,?,?)",
            [(r.league, r.season, r.team, r.number, r.player, r.jersey) for r in rows],
        )
    docs = [
        document(Membership(*columns))
        for columns in db.execute(
            "SELECT league, season, team, number, player, jersey FROM roster"
        )
    ]
    verify(docs, rows)
    with file.open("x", encoding="utf-8") as f:
        for item in docs:
            print(token(item), file=f)
    restored = [
        json.loads(line) for line in file.read_text(encoding="utf-8").splitlines()
    ]
    verify(restored, rows)
    return [decode(d) for d in restored]


def view(allowed, row, cache):
    # lesson: roster-view
    scope = (row.league, row.season, row.team)
    if scope not in allowed:
        raise PermissionError("outside team scope")
    slot = ("jersey-v1", token(address(row)))
    if slot not in cache:
        cache[slot] = row.jersey
    return cache[slot]
    # end


def require_failure(kind, fn, *args):
    try:
        fn(*args)
    except kind:
        return
    raise AssertionError(f"expected {kind.__name__}")


def main():
    with TemporaryDirectory() as folder, closing(sqlite3.connect(":memory:")) as db:
        path = Path(folder) / "teams.ndjson"
        got = copy(ROWS, db, path)
        assert set(got) == set(ROWS)
        assert db.execute(
            "SELECT count(*) FROM roster WHERE player='p8'"
        ).fetchone() == (2,)
        require_failure(
            sqlite3.IntegrityError,
            db.execute,
            "INSERT INTO roster SELECT * FROM roster WHERE team='A'",
        )
        print("3 memberships, 2 players")
    docs = [document(r) for r in ROWS]
    a, b, other = ROWS
    verify(docs[::-1])
    require_failure(ValueError, verify, docs + [docs[0]])
    require_failure(ValueError, verify, docs[1:])
    changed = [
        document(replace(a, jersey=b.jersey)),
        document(replace(b, jersey=a.jersey)),
        docs[2],
    ]
    require_failure(ValueError, verify, changed)
    for n in ("0", False, None, -1, 2**53):
        wrong = deepcopy(docs[0])
        wrong["key"]["pk"] = n
        require_failure(ValueError, decode, wrong)
    swapped = deepcopy(docs[0])
    swapped["key"]["loc"].reverse()
    require_failure(ValueError, decode, swapped)
    print("duplicate, missing, swapped and malformed rejected")
    cache = {}
    for row in (a, b, other):
        assert view({("L", 2026, row.team)}, row, cache) == row.jersey
    assert len(cache) == 3
    require_failure(PermissionError, view, {("L", 2026, "A")}, b, cache)
    print("A/0 12, B/0 31, unauthorized read denied")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    main()
