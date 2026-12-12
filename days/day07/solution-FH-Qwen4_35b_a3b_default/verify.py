"""Checks for the puzzle input: the SHOVEL answer must be forced.

The input repeats some subjects with different instructions (the "extra unrelated
instructions" the puzzle warns about), so a single pass is not obviously sound.
This script enumerates every interpretation the instructions allow and confirms
they all agree on SHOVEL.
"""

import re
from collections import defaultdict
from fractions import Fraction

import solution as S

AT = re.compile(r"^(\w+) is at (-?\d+),(-?\d+)$")
FR = re.compile(r"^(\w+) is ([+-]\d+),([+-]\d+) from (\w+)$")
BE = re.compile(r"^(\w+) is between (\w+) and (\w+)$")


def load(text):
    at, off, mid = defaultdict(set), defaultdict(set), defaultdict(set)
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if m := AT.match(line):
            at[m[1]].add((int(m[2]), int(m[3])))
        elif m := FR.match(line):
            off[m[1]].add(((int(m[2]), int(m[3])), m[4]))
        elif m := BE.match(line):
            mid[m[1]].add((m[2], m[3]))
        else:
            raise ValueError(line)
    return at, off, mid


def possibilities(name, at, off, mid, depth=0):
    """Every coordinate `name` could have under any allowed reading."""
    if depth > 60:
        raise RuntimeError("search too deep")
    if name in at:
        return set(at[name])
    out = set()
    if name in off:
        for (dx, dy), src in off[name]:
            for x, y in possibilities(src, at, off, mid, depth + 1):
                out.add((x + dx, y + dy))
        return out
    if name in mid:
        for a, b in mid[name]:
            for ax, ay in possibilities(a, at, off, mid, depth + 1):
                for bx, by in possibilities(b, at, off, mid, depth + 1):
                    if (ax + bx) % 2 == 0 and (ay + by) % 2 == 0:
                        out.add(((ax + bx) // 2, (ay + by) // 2))
        return out
    raise KeyError(name)


def main():
    example = (S.ROOT / "days/day07/part1.md").read_text()
    block = example.split("```text")[1].split("```")[0]
    assert S.resolve(*S.parse(block)) == (Fraction(10185), Fraction(13797)), "example failed"
    print("example from part1.md: 10185,13797 ok")

    text = (S.ROOT / "inputs/day07/puzzle_input.txt").read_text()
    point = S.resolve(*S.parse(text))
    print("solver answer:", f"{point[0]},{point[1]}")

    at, off, mid = load(text)
    ambiguous = sum(1 for v in list(at.values()) + list(off.values()) + list(mid.values()) if len(v) > 1)
    print(f"subjects with more than one instruction: {ambiguous}")

    all_values = possibilities("SHOVEL", at, off, mid)
    print("possible SHOVEL coordinates:", all_values)
    assert all_values == {(int(point[0]), int(point[1]))}, "answer is not forced"
    print("the answer is forced by the instructions")


if __name__ == "__main__":
    main()
