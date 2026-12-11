"""Day 11: Sprawling Warehouse - part 2.

Counts the starting accumulator values (location IDs) whose final
accumulator value is 2026. Works backwards: keep the set of accumulator
values before each instruction that lead to 2026, as disjoint integer
intervals.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from solution import INPUT, parse  # noqa: E402

NEG = -(10**40)
POS = 10**40
TARGET = 2026


def normalize(ivs):
    ivs = sorted((lo, hi) for lo, hi in ivs if lo <= hi)
    out = []
    for lo, hi in ivs:
        if out and lo <= out[-1][1] + 1:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
        else:
            out.append((lo, hi))
    return out


def intersect(a, b):
    out = []
    i = j = 0
    while i < len(a) and j < len(b):
        lo = max(a[i][0], b[j][0])
        hi = min(a[i][1], b[j][1])
        if lo <= hi:
            out.append((lo, hi))
        if a[i][1] < b[j][1]:
            i += 1
        else:
            j += 1
    return out


def complement(a):
    out = []
    prev = NEG
    for lo, hi in a:
        out.append((prev, lo - 1))
        prev = hi + 1
    out.append((prev, POS))
    return normalize(out)


def shift(a, d):
    return [(lo + d, hi + d) for lo, hi in a]


def reflect(a, x):
    # {x - s : s in a}
    return normalize([(x - hi, x - lo) for lo, hi in a])


def preimage(m, S):
    """Accumulator values v such that running instruction m on v gives a value in S."""
    cond_set = [(NEG, POS)]
    if m.group("op") == "<":
        cond_set = [(NEG, int(m.group("cond")) - 1)]
    elif m.group("op") == ">":
        cond_set = [(int(m.group("cond")) + 1, POS)]
    not_cond = complement(cond_set)

    if m.group("add") is not None:
        # T(v) = v + X  -> v in S - X
        t_pre = shift(S, -int(m.group("add")))
    else:
        # T(v) = X - v  -> v in X - S
        t_pre = reflect(S, int(m.group("sub")))

    taken = intersect(normalize(cond_set), normalize(t_pre))
    skipped = intersect(normalize(not_cond), normalize(S))
    return normalize(taken + skipped)


def count_starts(text: str, target: int = TARGET) -> int:
    program = parse(text)
    S = [(target, target)]
    for m in reversed(program):
        S = preimage(m, S)
    total = 0
    for lo, hi in S:
        if lo <= NEG // 2 or hi >= POS // 2:
            raise ValueError("unbounded solution set")
        total += hi - lo + 1
    return total


def main() -> None:
    print(count_starts(INPUT.read_text()))


if __name__ == "__main__":
    sys.exit(main())
