"""Return just cents, preserving order and hiding out-of-scope entries."""

import json
from pathlib import Path

from fjell_lib import MemoryStore
from fjell_types import Item, Key

from first import sample


def one(store, owner, number):
    if (
        type(number) is not int
        or not 0 <= number <= 2**53 - 1
    ):
        raise ValueError("invalid local number")
    item = store.get(
        Key("account", owner).child("entry", number)
    )
    if item is None:
        return None
    cents = item.to_dict()["cents"]
    if type(cents) is not int:
        raise ValueError("invalid amount")
    return cents


# lesson: py-batch
def batch(grant, requests, read):
    results = []
    for owner, number in requests:
        if owner != grant:
            results.append(None)
        else:
            results.append(read(owner, number))
    return results


# end


def validate(requests):
    if type(requests) is not list:
        raise ValueError("requests")
    for row in requests:
        if type(row) is not list or len(row) != 2:
            raise ValueError("query")
        owner, n = row
        if (
            type(owner) is not str
            or not owner
            or type(n) is not int
            or not 0 <= n <= 2**53 - 1
        ):
            raise ValueError("key")
    return requests


def main():
    queries = json.loads(
        (
            Path(__file__).resolve().parents[2]
            / "fixtures/batch.json"
        ).read_text()
    )
    validate(queries)
    for invalid in [False, "0", -1, None, 0.25, 2**53]:
        try:
            validate([["A", invalid]])
        except ValueError:
            continue
        raise AssertionError("Invalid key accepted")
    rows = sample()
    store = MemoryStore(rows)
    calls = []

    def read(owner, number):
        calls.append((owner, number))
        return one(store, owner, number)

    # lesson: py-spy
    answers = batch("A", queries, read)
    assert answers == [1250, None, None, 1250]
    assert calls == [("A", 0), ("A", 1), ("A", 0)]
    # end
    b = batch("B", queries, read)
    assert b == [None, 900, None, None]
    assert calls[3:] == [("B", 0)]
    assert batch("A", [], read) == []
    key = Key("account", "A").child("entry", 0)
    zero = MemoryStore(
        [
            Item(dict(r.to_dict(), cents=0))
            if r.key == key
            else r
            for r in rows
        ]
    )
    free = batch(
        "A", queries, lambda name, n: one(zero, name, n)
    )
    assert free == [0, None, None, 0]
    assert one(store, "A", 0) == 1250
    try:
        batch("A", [["A", False]], read)
    except ValueError:
        pass
    else:
        raise AssertionError("Boolean accepted")
    print(
        json.dumps(
            {"A": answers, "B": b, "zero": free},
            separators=(",", ":"),
        )
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    main()
