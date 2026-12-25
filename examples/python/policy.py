"""Isolate a grant and exercise a concurrent replacement with a real Fjell store."""

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from fjell_core import Conflict, copy_verified
from fjell_lib import Library, MemoryStore
from fjell_types import Invalid, Item, Key

from first import sample

ACCOUNT = Key("account", "A")
KEY = ACCOUNT.child("entry", 0)
OTHER = Key("account", "B").child("entry", 0)
LIMIT = 2**53 - 1


def candidate(row: Item, cents: int) -> Item:
    value = row.to_dict()
    value["cents"] = cents
    value["events"]["updated"]["at"] = (
        "2026-01-02T00:00:00.000Z"
    )
    return Item(value)


# lesson: py-policy
def may_replace(before, after):
    if before is None or after is None:
        return False
    if before.key.kt != "entry":
        return False
    if before.key.parent() != ACCOUNT:
        return False
    cents = after.to_dict().get("cents")
    if type(cents) is not int or abs(cents) > LIMIT:
        return False
    return candidate(before, cents) == after


# end


class Observed(MemoryStore):
    def __init__(self):
        super().__init__(sample())
        self.changes = []

    def replace(self, expected, replacement):
        self.changes.append(expected.key)
        super().replace(expected, replacement)


def rejected(fn, *args):
    try:
        fn(*args)
    except Invalid:
        return
    raise AssertionError("wrong change allowed")


def main():
    store = Observed()
    library = Library(store, may_replace)
    before = library.get(KEY)
    other = library.get(OTHER)
    assert before is not None and other is not None
    rejected(library.create, before)
    rejected(library.remove, before)
    rejected(library.replace, other, candidate(other, 1))
    rejected(library.replace, before, candidate(other, 1))
    wrong = candidate(before, 1300).to_dict()
    wrong["memo"] = "a change outside the grant"
    rejected(library.replace, before, Item(wrong))
    assert store.changes == []
    assert library.get(KEY) == before
    assert library.get(OTHER) == other
    library.replace(before, candidate(before, 0))
    assert store.changes == [KEY]
    assert library.get(KEY) == candidate(before, 0)
    print("policy ok, zero preserved")

    shared = MemoryStore(sample())
    boundary = Library(shared, may_replace)
    # lesson: py-race
    ready = Barrier(2, timeout=10)

    def write(value):
        old = boundary.get(KEY)
        assert old is not None
        new = candidate(old, value)
        ready.wait()
        try:
            boundary.replace(old, new)
        except Conflict:
            return None
        return new

    # end
    # lesson: py-winner
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(write, [1300, 1400]))
    winners = [r for r in results if r is not None]
    assert len(winners) == 1
    assert shared.get(KEY) == winners[0]
    assert shared.get(OTHER) == other
    # end
    print("one commit, one conflict, B unchanged")
    destination = MemoryStore()
    parent = shared.get(ACCOUNT)
    assert parent is not None
    destination.create(parent)
    # lesson: py-retry
    assert copy_verified(shared, destination, KEY)
    assert not copy_verified(shared, destination, KEY)
    winner = winners[0]
    assert destination.get(KEY) == winner
    revised = candidate(winner, 1500)
    destination.replace(winner, revised)
    try:
        copy_verified(shared, destination, KEY)
    except Conflict:
        assert destination.get(KEY) == revised
    else:
        raise AssertionError("divergence ignored")
    # end
    assert shared.get(KEY) == winner
    print("copy, retry and divergent destination checked")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    main()
