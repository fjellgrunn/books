"""Reconcile one closed roster after a relational and a document round trip."""

import json
import sqlite3
from contextlib import closing
from pathlib import Path

from fjell_schema import domain, project
from fjell_store_codec import StoreCodec
from fjell_types import Item, Key, loads

HERE = Path(__file__).resolve().parents[2] / "fixtures"
MODEL = domain(json.loads((HERE / "cup.json").read_text()))
CODEC = StoreCodec(MODEL, "cup")
CUP = CODEC.snapshot(
    loads((HERE / "cup-items.json").read_text())
)

DDL = """
PRAGMA foreign_keys = ON;
CREATE TABLE teams(id TEXT PRIMARY KEY NOT NULL);
CREATE TABLE players(id TEXT PRIMARY KEY NOT NULL);
CREATE TABLE seasons(
  club TEXT NOT NULL REFERENCES teams,
  season TEXT NOT NULL,
  PRIMARY KEY(club,season)
);
-- book: ddl
CREATE TABLE registrations(
  club TEXT NOT NULL,
  season TEXT NOT NULL,
  number INTEGER NOT NULL,
  player TEXT NOT NULL REFERENCES players,
  shirt INTEGER NOT NULL CHECK(shirt BETWEEN 1 AND 99),
  position TEXT NOT NULL,
  starts TEXT NOT NULL,
  ends TEXT,
  events TEXT NOT NULL,
  PRIMARY KEY(club,season,number),
  FOREIGN KEY(club,season) REFERENCES seasons
);
-- end
"""


def root(row: Item) -> Key:
    owner = row.key.parent()
    if owner is None:
        raise ValueError("A contained Item needs its owner")
    return owner


def flatten(row: Item) -> tuple:
    owner = root(row)
    data = row.to_dict()
    player = row.reference("player")
    if player is None:
        raise ValueError("The player link is required")
    return (
        owner.loc[0].lk,
        owner.pk,
        row.key.pk,
        player.pk,
        data["shirt"],
        data["position"],
        data["start"],
        data["end"],
        json.dumps(data["events"]),
    )


def inflate(r: sqlite3.Row) -> Item:
    # book: inflate
    team = Key("team", r["club"])
    owner = team.child("season", r["season"])
    key = owner.child("registration", r["number"])
    player = Key("player", r["player"])
    # end
    return Item(
        {
            "key": key.to_dict(),
            "events": json.loads(r["events"]),
            "refs": {"player": {"key": player.to_dict()}},
            "position": r["position"],
            "shirt": r["shirt"],
            "start": r["starts"],
            "end": r["ends"],
        }
    )


def round_trip(rows: list[Item]) -> list[Item]:
    """Normalize the roster only. Other kinds keep their original documents."""
    with closing(sqlite3.connect(":memory:")) as db:
        db.row_factory = sqlite3.Row
        db.executescript(DDL)
        with db:
            for kind, table in (
                ("player", "players"),
                ("team", "teams"),
            ):
                db.executemany(
                    "INSERT INTO " + table + " VALUES (?)",
                    [
                        (r.key.pk,)
                        for r in rows
                        if r.key.kt == kind
                    ],
                )
            db.executemany(
                "INSERT INTO seasons VALUES (?,?)",
                [
                    (root(r).pk, r.key.pk)
                    for r in rows
                    if r.key.kt == "season"
                ],
            )
            db.executemany(
                "INSERT INTO registrations VALUES (?,?,?,?,?,?,?,?,?)",
                [
                    flatten(r)
                    for r in rows
                    if r.key.kt == "registration"
                ],
            )
        records = db.execute(
            "SELECT * FROM registrations ORDER BY club,season,number"
        )
        other = [
            r for r in rows if r.key.kt != "registration"
        ]
        return CODEC.snapshot(
            other + [inflate(r) for r in records]
        )


# A container holds the same exact Item keys inside each season.
def document(rows: list[Item]) -> str:
    body = {
        "seasons": [
            {
                "season": s.to_dict(),
                "members": [
                    r.to_dict()
                    for r in rows
                    if r.key.kt == "registration"
                    and r.key.parent() == s.key
                ],
            }
            for s in rows
            if s.key.kt == "season"
        ],
        "others": [
            r.to_dict()
            for r in rows
            if r.key.kt not in ("registration", "season")
        ],
    }
    return json.dumps(body)


def reopen(text: str) -> list[Item]:
    raw = json.loads(text)
    if set(raw) != {"seasons", "others"}:
        raise ValueError("Unexpected container")
    rows = [Item(r) for r in raw["others"]]
    if any(
        r.key.kt in ("registration", "season") for r in rows
    ):
        raise ValueError("Misplaced record")
    for group in raw["seasons"]:
        if set(group) != {"season", "members"}:
            raise ValueError("Unexpected group")
        # book: ownercheck
        season = Item(group["season"])
        if season.key.kt != "season":
            raise ValueError("Expected season")
        rows.append(season)
        for data in group["members"]:
            member = Item(data)
            if member.key.kt != "registration":
                raise ValueError("Expected registration")
            if member.key.parent() != season.key:
                raise ValueError("Misplaced registration")
            rows.append(member)
        # end
    return CODEC.snapshot(rows)


def index(rows: list[Item]) -> dict[Key, Item]:
    return {r.key: r for r in CODEC.snapshot(rows)}


def demonstrate() -> None:
    original = index(CUP)
    restored = round_trip(CUP)
    assert index(restored) == original
    text = document(restored)
    result = index(reopen(text))
    assert original == result
    # Wrong nesting still has every key. The envelope check must catch it.
    bad = json.loads(text)
    home, away = bad["seasons"]
    away["members"].append(home["members"].pop(0))
    try:
        reopen(json.dumps(bad))
    except ValueError as exc:
        assert str(exc) == "Misplaced registration"
    else:
        raise AssertionError("The wrong owner was accepted")
    # book: goal
    game = Key("match", "m42")
    worn = result[game.child("appearance", 0)]
    reg = result[worn.reference("registration")]
    player = result[reg.reference("player")]
    card = project(MODEL, player.to_dict(), "directory")
    assert card["fields"]["name"] == "Mina Solberg"
    # end
    assert worn.to_dict()["goals"] == 1
    print(
        "27 Items | 8 SQL registrations | 2 seasons | Mina Solberg"
    )


if __name__ == "__main__":
    demonstrate()
