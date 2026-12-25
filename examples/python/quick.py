"""The five-record quick start."""

import json
import sys
from pathlib import Path

from fjell_schema import domain, project
from fjell_store_codec import StoreCodec
from fjell_types import Invalid, Key, loads

here = Path(__file__).resolve().parents[2] / "fixtures"
model = domain(
    json.loads((here / "ledger.json").read_text())
)
raw = loads((here / "ledger-items.json").read_text())

# book: quick.py
codec = StoreCodec(model, "travel")
rows = codec.snapshot(raw)
owner = Key("account", "acct-7").child(
    "statement", "2026-11"
)
key = owner.child("entry", 0)
first = next(row for row in rows if row.key == key)
packet = codec.pack(first)
item = codec.unpack(packet.body, key)
# end

assert item == first
view = project(model, item.to_dict(), "summary")

# book: sum
entries = [
    row.to_dict()
    for row in rows
    if row.key.kt == "entry" and row.key.parent() == owner
]
assert {row["currency"] for row in entries} == {"USD"}
total = sum(row["amountMinor"] for row in entries)
# end

# book: refusal
try:
    codec.unpack(packet.body, owner.child("entry", 1))
except Invalid:
    pass
else:
    raise RuntimeError("Wrong key accepted")
# end
try:
    codec.snapshot(rows[:4])
except ValueError:
    pass
else:
    raise RuntimeError("Missing merchant accepted")

result = {
    "entry": key.pk,
    "rows": len(rows),
    **view["fields"],
    "totalMinor": total,
}
assert result == {
    "entry": 0,
    "rows": 5,
    "currency": "USD",
    "amountMinor": -1250,
    "totalMinor": -3550,
}
if sys.argv[1:] == ["--emit"]:
    print(packet.body)
else:
    if sys.argv[1:] == ["--receive"]:
        body = sys.stdin.read().rstrip()
        if codec.unpack(body, key) != first:
            raise RuntimeError("Relay mismatch")
        other = Key("account", "acct-8").child(
            "statement", "2026-11"
        )
        for wrong in (
            owner.child("entry", 1),
            other.child("entry", 0),
        ):
            try:
                codec.unpack(body, wrong)
            except Invalid:
                continue
            raise RuntimeError(
                "Relay key mismatch accepted"
            )
    print(json.dumps(result))
