"""Day 6: Obscured Airfield.

Part One: the instruction manual is the adjacency of a square grid of lights
(each light wired to its orthogonal neighbours). Reconstruct the grid and
report the light ID exactly in the middle.

Part Two: the grid can be flipped/rotated. Lights 1, 2 and 3 are pinned to
known coordinates; that fixes a unique lattice isometry (one of the 8 dihedral
symmetries plus a translation). Report where light 2026 lands.
"""

import os
from collections import defaultdict


def build_graph(path):
    """Parse the manual into an undirected adjacency map."""
    adj = defaultdict(set)
    for line in open(path):
        line = line.strip()
        if not line:
            continue
        left, right = line.split("-", 1)
        a = int(left)
        for b in right.split(","):
            b = int(b)
            adj[a].add(b)
            adj[b].add(a)
    return adj


def walk_edge(adj, start, first):
    """Walk a straight grid edge from `start` through `first` to the next corner.

    At each non-corner edge node the continuing neighbour is the one with the
    smaller degree (interior neighbours have a higher degree).
    """
    edge = [start, first]
    cur, prev = first, start
    while len(adj[cur]) != 2:
        others = [m for m in adj[cur] if m != prev]
        nxt = min(others, key=lambda m: len(adj[m]))
        edge.append(nxt)
        cur, prev = nxt, cur
    return edge


def reconstruct_grid(adj):
    """Return {light_id: (row, col)} for the reconstructed square grid."""
    if len(adj) == 1:
        return {next(iter(adj)): (0, 0)}

    # The four corners are the only degree-2 nodes (both neighbours degree 3).
    corner = next(
        n for n in adj
        if len(adj[n]) == 2 and all(len(adj[m]) == 3 for m in adj[n])
    )

    # The two neighbours of the corner start the top row and left column.
    first, second = list(adj[corner])
    row = walk_edge(adj, corner, first)
    col = walk_edge(adj, corner, second)
    n = len(row)

    grid = {}
    for c, node in enumerate(row):
        grid[(0, c)] = node
    for r, node in enumerate(col):
        grid[(r, 0)] = node

    # Fill the interior: each cell is the shared neighbour of the cell above it
    # and the cell to its left, excluding the already-placed diagonal cell.
    for r in range(1, n):
        for c in range(1, n):
            above = grid[(r - 1, c)]
            left = grid[(r, c - 1)]
            common = adj[above] & adj[left]
            candidates = [x for x in common if x != grid[(r - 1, c - 1)]]
            grid[(r, c)] = candidates[0]

    coords = {node: (r, c) for (r, c), node in grid.items()}
    return coords


# The 8 dihedral symmetries of the square lattice.
SYMMETRIES = [
    lambda x, y: (x, y),
    lambda x, y: (-x, y),
    lambda x, y: (x, -y),
    lambda x, y: (-x, -y),
    lambda x, y: (y, x),
    lambda x, y: (-y, x),
    lambda x, y: (y, -x),
    lambda x, y: (-y, -x),
]


def part_one(coords, n):
    """The light exactly in the middle of the n x n grid."""
    center = (n - 1) // 2
    for node, (r, c) in coords.items():
        if r == center and c == center:
            return node


def part_two(coords, t1, t2, t3, query):
    """Find the unique lattice isometry pinning lights 1,2,3 to t1,t2,t3 and
    return where `query` lands under it."""
    p1 = coords[1]
    p2 = coords[2]
    p3 = coords[3]
    for S in SYMMETRIES:
        s1 = S(*p1)
        s2 = S(*p2)
        s3 = S(*p3)
        if (s2[0] - s1[0], s2[1] - s1[1]) != (t2[0] - t1[0], t2[1] - t1[1]):
            continue
        if (s3[0] - s1[0], s3[1] - s1[1]) != (t3[0] - t1[0], t3[1] - t1[1]):
            continue
        tx, ty = t1[0] - s1[0], t1[1] - s1[1]
        sx, sy = S(*coords[query])
        return (sx + tx, sy + ty)
    raise ValueError("no consistent orientation found")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.abspath(os.path.join(here, "..", "..", ".."))
    path = os.path.join(root, "inputs", "day06", "puzzle_input.txt")

    adj = build_graph(path)
    coords = reconstruct_grid(adj)
    n = int(round(len(coords) ** 0.5))

    center = part_one(coords, n)
    oriented = part_two(coords, (47, 30), (29, 59), (56, 35), 2026)

    print(f"Part 1: {center}")
    print(f"Part 2: {oriented[0]},{oriented[1]}")


if __name__ == "__main__":
    main()
