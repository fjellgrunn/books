"""A conditional edit, a stale retry and a guarded remove."""

from fjell_core import Conflict, Duplicate
from fjell_lib import MemoryStore
from fjell_types import Item, Key

from first import amount, sample

# lesson: py-create
store = MemoryStore()
for item in sample():
    store.create(item)
# end

# lesson: py-owner
account = Key("account", "A")
key = account.child("entry", 0)
other = Key("account", "B").child("entry", 0)
assert key != other
assert key.parent() == account
# end

# lesson: py-page
rows = store.children("entry", account, limit=10)
assert [row.key for row in rows] == [key]
# end

# lesson: py-change
old = store.get(key)
assert old is not None
data = old.to_dict()
data["cents"] = 1300
data["events"]["updated"]["at"] = "2026-01-02T00:00:00.000Z"
new = Item(data)
# end

# lesson: py-duplicate
try:
    store.create(new)
except Duplicate:
    assert store.get(key) == old
else:
    raise AssertionError("Duplicate accepted")
# end

# lesson: py-stale
store.replace(old, new)
try:
    store.replace(old, old)
except Conflict:
    assert store.get(key) == new
else:
    raise AssertionError("Stale write accepted")
# end

assert amount(store, "A", 0) == 1300
assert amount(store, "B", 0) == 900

# lesson: py-delete
try:
    store.remove(old)
except Conflict:
    assert store.get(key) == new
else:
    raise AssertionError("Stale delete accepted")
store.remove(new)
assert store.get(key) is None
# end
assert amount(store, "B", 0) == 900
print("A 1250 -> 1300 -> missing")
print("B 900")
