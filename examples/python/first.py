"""Read the same local ID under two accounts. All amounts are in cents."""

from pathlib import Path

from fjell_lib import MemoryStore
from fjell_types import Key, loads


def sample():
    # lesson: py-load
    folder = (
        Path(__file__).resolve().parents[2] / "fixtures"
    )
    return loads((folder / "entries.json").read_text())
    # end


# lesson: py-find
def amount(store, account, number):
    owner = Key("account", account)
    key = owner.child("entry", number)
    item = store.get(key)
    if item is None:
        return "missing"
    return item.to_dict()["cents"]


# end

if __name__ == "__main__":
    # lesson: py-read
    store = MemoryStore(sample())
    print(amount(store, "A", 0))
    print(amount(store, "B", 0))
    print(amount(store, "A", 1))
    # end
