"""Store two versions of the same set in a temporary DuckDB database."""

import json
from pathlib import Path

import duckdb
from fjell_core import Duplicate
from fjell_lib_duckdb import DuckArchive
from fjell_schema import domain, patch, project
from fjell_store_codec import StoreCodec
from fjell_types import Item, Key

from first import amount, sample

folder = Path(__file__).resolve().parents[2] / "fixtures"
model = domain(
    json.loads((folder / "accounts.json").read_text())
)
codec = StoreCodec(model, "sample")
rows = codec.snapshot(sample())
key = Key("account", "A").child("entry", 0)
old = next(item for item in rows if item.key == key)

# lesson: py-view
view = project(model, old.to_dict(), "amount")
assert view["fields"] == {"cents": 1250}
# end
assert "memo" in old.to_dict()
data = patch(
    model, old.to_dict(), {"cents": 1300}, ["cents"]
)
data["events"]["updated"]["at"] = "2026-01-02T00:00:00.000Z"
new = Item(data)
updated = [new if r.key == key else r for r in rows]

# lesson: py-capture
with duckdb.connect(":memory:") as db:
    archive = DuckArchive(db, codec)
    archive.initialize()
    archive.capture("before", rows)
    archive.capture("after", updated)
    # end

    # lesson: py-history
    before = archive.at("before")
    after = archive.at("after")
    assert amount(before, "A", 0) == 1250
    assert amount(after, "A", 0) == 1300
    # end

    assert before.verify() == after.verify() == 4
    assert amount(before, "B", 0) == 900
    assert amount(after, "B", 0) == 900
    try:
        archive.capture("before", updated)
    except Duplicate:
        assert before.get(key) == old
    else:
        raise AssertionError("Duplicate edition accepted")
    print("before 1250")
    print("after 1300")
