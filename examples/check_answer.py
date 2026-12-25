"""Check an agent's batch result without loading or evaluating the agent's program."""

import json
import sys
from pathlib import Path

EXPECTED = {
    "A": [1250, None, None, 1250],
    "B": [None, 900, None, None],
    "zero": [0, None, None, 0],
}


def unique(fields):
    obj = {}
    for k, v in fields:
        if k in obj:
            raise ValueError("duplicate label")
        obj[k] = v
    return obj


def check(text):
    if len(text) > 16384:
        raise ValueError("response too large")
    # lesson: quick-judge
    result = json.loads(text, object_pairs_hook=unique)
    if type(result) is not dict or set(result) != set(EXPECTED):
        raise ValueError("unexpected fields")
    for case, want in EXPECTED.items():
        got = result[case]
        if type(got) is not list or len(got) != len(want):
            raise ValueError("wrong result shape")
        for x, y in zip(got, want, strict=True):
            if type(x) is not type(y) or x != y:
                raise ValueError("wrong type or amount")
    # end


def self_test():
    valid = json.dumps(EXPECTED)
    check(valid)
    bad = [
        valid.replace("1250", "900", 1),
        valid.replace("null", "900", 1),
        valid.replace("[0,", "[false,"),
        valid.replace("[0,", '["0",'),
        valid.replace("[0,", "[null,"),
        valid.replace("[0,", "[0.0,"),
        valid.replace("1250, null, null, 1250", "1250, null, null"),
        valid.replace('{"A"', '{"memo":"private","A"'),
        valid.replace('{"A"', '{"A":[], "A"'),
        "null",
        "[]",
        "{",
    ]
    for i, text in enumerate(bad):
        try:
            check(text)
        except ValueError:
            continue
        raise AssertionError(f"Negative case {i} passed")
    print("1 valid answer and 12 counterexamples checked")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        self_test()
    elif len(sys.argv) == 2:
        try:
            if sys.argv[1] == "-":
                check(sys.stdin.read(16385))
            else:
                path = Path(sys.argv[1])
                if not path.is_file() or path.stat().st_size > 16384:
                    raise ValueError("expected a small JSON file")
                check(path.read_text())
        except (OSError, ValueError, RecursionError) as exc:
            raise SystemExit(
                "Answer rejected. Check shape, amount, scope and order."
            ) from exc
        print("All 12 public values match")
    else:
        raise SystemExit("Usage: python3 examples/check_answer.py [FILE|-]")
