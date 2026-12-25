"""A worked response to the overview exercise. All inputs are decoded synthetic memberships."""

from dataclasses import replace
from itertools import permutations

from roster import ROWS, decode, document


def public_roster(rows, league, season, allowed):
    # lesson: roster-solution
    players = {}
    for r in rows:
        scope = (r.league, r.season, r.team)
        if scope not in allowed:
            continue
        if scope[:2] != (league, season):
            continue
        teams = players.setdefault(r.player, [])
        teams.append((r.team, r.jersey))
    return sorted((k, sorted(v)) for k, v in players.items())
    # end


def main():
    a = ("L", 2026, "A")
    b = ("L", 2026, "B")
    snapshot = [document(row) for row in ROWS]
    rows = [decode(d) for d in snapshot]
    for perm in permutations(rows):
        assert public_roster(perm, "L", 2026, {a, b}) == [
            ("p8", [("A", 12), ("B", 31)]),
            ("p9", [("B", 12)]),
        ]
        assert public_roster(perm, "L", 2026, {a}) == [("p8", [("A", 12)])]
        assert not public_roster(perm, "L", 2025, {a, b})
        assert not public_roster(perm, "L", 2026, set())
    extra = replace(rows[0], league="Other", player="p99")
    assert public_roster(rows + [extra], "L", 2026, {a, ("Other", 2026, "A")}) == [
        ("p8", [("A", 12)])
    ]
    assert [document(row) for row in rows] == snapshot
    print("6 orders, 2 scopes and an empty season verified")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python with assertions enabled")
    main()
