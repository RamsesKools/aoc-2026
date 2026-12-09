"""Advent of Code 2026 day 6: Obscured Airfield."""

import math
import sys
from fractions import Fraction
from collections import defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "inputs" / "day06" / "puzzle_input.txt"

EXAMPLE = """\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""


def parse(text: str) -> dict[str, set[str]]:
    adj: dict[str, set[str]] = defaultdict(set)
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        light, rest = line.split("-", 1)
        light = light.strip()
        adj[light]  # make sure isolated entries still exist
        for other in rest.split(","):
            other = other.strip()
            if other:
                adj[light].add(other)
                adj[other].add(light)
    return adj


def bfs(adj: dict[str, set[str]], start: str) -> dict[str, int]:
    dist = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for nxt in adj[node]:
            if nxt not in dist:
                dist[nxt] = dist[node] + 1
                queue.append(nxt)
    return dist


def layout(adj: dict[str, set[str]]) -> dict[str, tuple[int, int]]:
    """Recover (row, col) for every light and verify it is a full square grid."""
    count = len(adj)
    side = math.isqrt(count)
    assert side * side == count, f"{count} lights is not a square grid"
    if side == 1:
        return {next(iter(adj)): (0, 0)}

    corners = [node for node, nbrs in adj.items() if len(nbrs) == 2]
    assert len(corners) == 4, f"expected 4 corners, found {len(corners)}"

    origin = corners[0]
    d0 = bfs(adj, origin)
    assert len(d0) == count, "grid is not connected"
    # A corner sharing a side with the origin lies at distance side - 1.
    other = next(c for c in corners[1:] if d0[c] == side - 1)
    d1 = bfs(adj, other)

    # origin at (0, 0), other at (0, side - 1):
    # d0 = r + c, d1 = r + (side - 1 - c)
    coords: dict[str, tuple[int, int]] = {}
    for node in adj:
        twice_r = d0[node] + d1[node] - (side - 1)
        twice_c = d0[node] - d1[node] + (side - 1)
        assert twice_r % 2 == 0 and twice_c % 2 == 0, f"bad parity at {node}"
        r, c = twice_r // 2, twice_c // 2
        assert 0 <= r < side and 0 <= c < side, f"{node} off grid at {(r, c)}"
        coords[node] = (r, c)

    assert len(set(coords.values())) == count, "two lights share a position"
    edges = 0
    for node, nbrs in adj.items():
        r, c = coords[node]
        for nxt in nbrs:
            r2, c2 = coords[nxt]
            assert abs(r - r2) + abs(c - c2) == 1, f"wire {node}-{nxt} is not a grid edge"
            edges += 1
    assert edges // 2 == 2 * side * (side - 1), "grid is missing wires"
    return coords


def part1(text: str) -> str:
    adj = parse(text)
    coords = layout(adj)
    side = math.isqrt(len(adj))
    assert side % 2 == 1, "even grid has no single middle light"
    mid = (side // 2, side // 2)
    (answer,) = [node for node, pos in coords.items() if pos == mid]
    return answer


# The 8 symmetries of the square (rotations and reflections) as 2x2 matrices.
SYMMETRIES = [
    ((a, b), (c, d))
    for a, b, c, d in [
        (1, 0, 0, 1),
        (0, -1, 1, 0),
        (-1, 0, 0, -1),
        (0, 1, -1, 0),
        (1, 0, 0, -1),
        (-1, 0, 0, 1),
        (0, 1, 1, 0),
        (0, -1, -1, 0),
    ]
]

ANCHORS = {"1": (47, 30), "2": (29, 59), "3": (56, 35)}
EXAMPLE_ANCHORS = {"1": (11, 20), "2": (10, 22), "3": (12, 20)}


def apply(m, v):
    return (m[0][0] * v[0] + m[0][1] * v[1], m[1][0] * v[0] + m[1][1] * v[1])


def part2(text: str, anchors: dict[str, tuple[int, int]], target: str) -> str:
    """Place the grid by rotation/reflection, uniform scale and translation."""
    coords = layout(parse(text))
    (base, base_q), *rest = anchors.items()
    base_p = coords[base]

    answers = set()
    for m in SYMMETRIES:
        scale = None
        ok = True
        for light, q in rest:
            p = coords[light]
            v = apply(m, (p[0] - base_p[0], p[1] - base_p[1]))
            want = (q[0] - base_q[0], q[1] - base_q[1])
            # need scale * v == want for a single positive scale
            for vi, wi in zip(v, want):
                if vi == 0:
                    ok = ok and wi == 0
                else:
                    s = Fraction(wi, vi)
                    ok = ok and s > 0 and (scale is None or s == scale)
                    scale = s if ok else scale
        if not ok or scale is None:
            continue
        p = coords[target]
        v = apply(m, (p[0] - base_p[0], p[1] - base_p[1]))
        x = base_q[0] + scale * v[0]
        y = base_q[1] + scale * v[1]
        answers.add((x, y))

    assert len(answers) == 1, f"placement not unique: {answers}"
    ((x, y),) = answers
    assert x.denominator == 1 and y.denominator == 1, (x, y)
    return f"{x},{y}"


def main() -> None:
    assert part1(EXAMPLE) == "6", part1(EXAMPLE)
    assert part2(EXAMPLE, EXAMPLE_ANCHORS, "7") == "12,22", part2(
        EXAMPLE, EXAMPLE_ANCHORS, "7"
    )
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else INPUT
    text = path.read_text()
    print("Part 1:", part1(text))
    print("Part 2:", part2(text, ANCHORS, "2026"))


if __name__ == "__main__":
    main()
