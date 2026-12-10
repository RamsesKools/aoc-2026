"""Day 6: Obscured Airfield — Parts One and Two.

The instruction manual describes an undirected graph of lights. The lights
form a full square grid (every orthogonally adjacent pair is connected).

Part One: the ID of the light exactly in the middle of the grid.
Part Two: after flipping/rotating the grid so lights 1, 2, 3 land on given
coordinates, the coordinates of light 2026.

Shared idea: reconstruct each light's grid coordinate, then (for Part Two)
solve for the unique rigid transformation (isometry) that maps the grid
triangle of lights 1/2/3 onto the given target triangle, and apply it to
light 2026.
"""

from collections import deque
from fractions import Fraction
from pathlib import Path
import sys

EXAMPLE1 = """\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""

# Part Two example (same 3x3 grid): anchors 1,2,3 and the expected light 7.
EXAMPLE2_TARGETS = {1: (11, 20), 2: (10, 22), 3: (12, 20)}
EXAMPLE2_EXPECTED_7 = (12, 22)

# Part Two real anchors and the light we care about.
REAL_TARGETS = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
REAL_TARGET_LIGHT = 2026


def parse(text: str) -> dict[int, set[int]]:
    """Parse 'id-a,b,c' lines into an undirected adjacency dict."""
    adj: dict[int, set[int]] = {}
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        head, rest = line.split("-", 1)
        a = int(head)
        neighbors = {int(x) for x in rest.split(",")}
        adj.setdefault(a, set()).update(neighbors)
        for b in neighbors:  # connections aren't directional
            adj.setdefault(b, set()).add(a)
    return adj


def bfs(adj: dict[int, set[int]], start: int) -> dict[int, int]:
    dist = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for nxt in adj[node]:
            if nxt not in dist:
                dist[nxt] = dist[node] + 1
                queue.append(nxt)
    return dist


def grid_coords(adj: dict[int, set[int]]) -> dict[int, tuple[int, int]]:
    """Reconstruct (row, col) coordinates for every light.

    Pick a corner as origin; a light's coordinate follows from its
    Manhattan distances to two corners that are adjacent along an edge.
    """
    nodes = set(adj)
    side = round(len(nodes) ** 0.5)
    assert side * side == len(nodes), "light count is not a perfect square"

    corners = [x for x in nodes if len(adj[x]) == 2]
    assert len(corners) == 4, f"expected 4 corners, found {len(corners)}"

    origin = corners[0]
    d_origin = bfs(adj, origin)
    # A corner adjacent to the origin along a grid edge is at distance side-1.
    edge_corner = next(c for c in corners if c != origin and d_origin[c] == side - 1)
    d_edge = bfs(adj, edge_corner)

    coords = {}
    for v in nodes:
        row = (d_origin[v] + d_edge[v] - (side - 1)) // 2
        col = d_origin[v] - row
        assert 0 <= row < side and 0 <= col < side
        coords[v] = (row, col)
    assert len(set(coords.values())) == len(nodes), "coordinate collision"
    return coords


def middle_light(adj: dict[int, set[int]]) -> int:
    """Part One: the light with minimum eccentricity (max distance to corners)."""
    nodes = set(adj)
    start = next(iter(nodes))
    assert len(bfs(adj, start)) == len(nodes), "graph is not connected"

    side = round(len(nodes) ** 0.5)
    assert side % 2 == 1, "even-sized grid has no single middle light"

    corners = [x for x in nodes if len(adj[x]) == 2]
    assert len(corners) == 4
    assert sum(1 for x in nodes if len(adj[x]) == 3) == 4 * (side - 2)
    assert sum(1 for x in nodes if len(adj[x]) == 4) == (side - 2) ** 2

    corner_dists = [bfs(adj, c) for c in corners]
    ecc = {v: max(d[v] for d in corner_dists) for v in nodes}
    best = min(ecc.values())
    winners = sorted(v for v in nodes if ecc[v] == best)
    assert len(winners) == 1, f"middle light is not unique: {winners}"
    assert best == side - 1
    return winners[0]


def rigid_transform(
    sources: dict[int, tuple[int, int]],
    targets: dict[int, tuple[int, int]],
) -> tuple[Fraction, ...]:
    """Unique isometry f(x)=Rx+t sending each source id to its target.

    Solved exactly with Fractions from two source vectors; orthogonality and
    all source/target pairs are asserted.
    """
    ids = sorted(sources)
    assert len(ids) == 3
    (i1, i2, i3) = ids
    P1, P2, P3 = sources[i1], sources[i2], sources[i3]
    T1, T2, T3 = targets[i1], targets[i2], targets[i3]

    vx, vy = P2[0] - P1[0], P2[1] - P1[1]
    ux, uy = P3[0] - P1[0], P3[1] - P1[1]
    wx, wy = T2[0] - T1[0], T2[1] - T1[1]
    zx, zy = T3[0] - T1[0], T3[1] - T1[1]

    # Congruence: the two triangles must have equal squared side lengths.
    assert vx * vx + vy * vy == wx * wx + wy * wy
    assert ux * ux + uy * uy == zx * zx + zy * zy

    det = Fraction(vx * uy - vy * ux)
    assert det != 0, "sources are collinear"
    a = Fraction(uy * wx - vy * zx, det)
    b = Fraction(-ux * wx + vx * zx, det)
    c = Fraction(uy * wy - vy * zy, det)
    d = Fraction(-ux * wy + vx * zy, det)
    # R must be orthogonal.
    assert a * a + c * c == 1 and b * b + d * d == 1 and a * b + c * d == 0

    t0 = T1[0] - (a * P1[0] + b * P1[1])
    t1 = T1[1] - (c * P1[0] + d * P1[1])
    R = (a, b, c, d, t0, t1)
    for i in ids:  # every source must land on its target
        assert apply(R, sources[i]) == targets[i]
    return R


def apply(R: tuple[Fraction, ...], p: tuple[int, int]) -> tuple[Fraction, Fraction]:
    a, b, c, d, t0, t1 = R
    return (a * p[0] + b * p[1] + t0, c * p[0] + d * p[1] + t1)


def placed_coords(
    coords: dict[int, tuple[int, int]],
    targets: dict[int, tuple[int, int]],
) -> dict[int, tuple[Fraction, Fraction]]:
    """Rigid transform placing `targets` on their coordinates, applied to all."""
    R = rigid_transform({k: coords[k] for k in targets}, targets)
    return {v: apply(R, p) for v, p in coords.items()}


def main() -> None:
    # --- Part One example: middle light is 6 ---
    assert middle_light(parse(EXAMPLE1)) == 6, "part 1 example failed"

    # --- Part Two example: light 7 lands at (12, 22) ---
    ex_coords = grid_coords(parse(EXAMPLE1))
    ex_placed = placed_coords(ex_coords, EXAMPLE2_TARGETS)
    assert ex_placed[7] == tuple(Fraction(x) for x in EXAMPLE2_EXPECTED_7), \
        f"part 2 example failed: {ex_placed[7]}"

    # --- Real input ---
    if len(sys.argv) > 1:
        text = Path(sys.argv[1]).read_text()
    else:
        text = Path("inputs/day06/puzzle_input.txt").read_text()
    adj = parse(text)

    part1 = middle_light(adj)
    coords = grid_coords(adj)
    placed = placed_coords(coords, REAL_TARGETS)
    part2 = placed[REAL_TARGET_LIGHT]

    print("example OK (part 1 = 6, part 2 light 7 = (12,22))")
    print(f"part1={part1}")
    print(f"part2={part2[0]},{part2[1]}")


if __name__ == "__main__":
    main()