"""Two seasons, one shirt change and two closed editions."""

import json
from pathlib import Path

import duckdb
from fjell_core import Conflict, Duplicate
from fjell_lib import MemoryStore
from fjell_lib_duckdb import DuckArchive
from fjell_schema import Invalid, domain, patch, project
from fjell_store_codec import StoreCodec
from fjell_types import Item, Key, loads

here = Path(__file__).resolve().parents[2] / "fixtures"
model = domain(json.loads((here / "cup.json").read_text()))

# book: office
codec = StoreCodec(model, "cup")
rows = codec.snapshot(
    loads((here / "cup-items.json").read_text())
)
desk = MemoryStore(rows)
# end


def season(team: str) -> Key:
    return Key("team", team).child("season", "2026")


def require(reader, key: Key) -> Item:
    item = reader.get(key)
    if item is None or item.key != key:
        raise LookupError("Missing or misplaced row")
    return item


# book: roster
home = season("harbor")
away = season("summit")
members = desk.children("registration", home)
zero = home.child("registration", 0)
other = away.child("registration", 0)
assert zero != other
assert len(members) == 4
# end
# book: page
first_page = desk.children("registration", home, limit=2)
rest = desk.children(
    "registration", home, limit=2, offset=2
)
assert first_page + rest == members
assert all(row.key.parent() == home for row in members)
# end
assert [row.to_dict()["shirt"] for row in members] == [
    7,
    1,
    9,
    4,
]

# book: public
record = require(desk, zero)
card = project(model, record.to_dict(), "roster")
assert card["fields"] == {
    "position": "Forward",
    "shirt": 7,
}
# end

# book: linked
person = require(desk, record.reference("player"))
public = project(model, person.to_dict(), "directory")
assert public["fields"]["name"] == "Mina Solberg"
# end


# book: edit.py
def edit(old: Item, shirt: int, grant: Key) -> Item:
    if old.key.parent() != grant:
        raise PermissionError
    fields = {"shirt": shirt}
    raw = patch(model, old.to_dict(), fields, ["shirt"])
    raw["events"]["updated"]["at"] = (
        "2026-06-20T10:00:00.000Z"
    )
    return Item(raw)


# end

wrong_year = Key("team", "harbor").child("season", "2025")
for target, grant in [(other, home), (zero, wrong_year)]:
    try:
        edit(require(desk, target), 17, grant)
    except PermissionError:
        pass
    else:
        raise RuntimeError("Out-of-scope edit")

# book: shirt
for bad in (0, 100, True):
    try:
        edit(record, bad, home)
    except Invalid:
        pass
    else:
        raise RuntimeError("Invalid shirt accepted")
assert require(desk, zero) == record
# end

# book: stale
winner = edit(record, 17, home)
late = edit(record, 19, home)
desk.replace(record, winner)
try:
    desk.replace(record, late)
except Conflict:
    assert require(desk, zero) == winner
else:
    raise RuntimeError("The late edit won")
# end
assert require(desk, other).to_dict()["shirt"] == 7

# book: editions
updated = [require(desk, row.key) for row in rows]
with duckdb.connect(":memory:") as db:
    archive = DuckArchive(db, codec)
    archive.initialize()
    archive.capture("whistle", rows)
    archive.capture("june20", updated)
    before = archive.at("whistle")
    after = archive.at("june20")
    # end
    # book: twice
    try:
        archive.capture("whistle", updated)
    except Duplicate:
        pass
    else:
        raise RuntimeError("Replaced a closed edition")
    assert before.verify() == after.verify() == 27
    # end
    changes = [
        item.key
        for item in rows
        if require(before, item.key)
        != require(after, item.key)
    ]
    assert changes == [zero]
    # book: scores
    game = Key("match", "m42")
    worn = game.child("appearance", 0)
    assert require(before, zero).to_dict()["shirt"] == 7
    assert require(after, zero).to_dict()["shirt"] == 17
    assert require(after, worn).to_dict()["shirt"] == 7
    goals = after.total("appearance", game, "goals")
    assert goals == 3
    # end
print("Harbor 17 | Summit 7 | match 7 | goals 3")
