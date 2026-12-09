"""Day 6 part 1: find the light in the middle of the square grid."""

import sys
from collections import deque
from pathlib import Path
from math import isqrt


def parse(text: str) -> dict[int, set[int]]:
    graph: dict[int, set[int]] = {}
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        head, tail = line.split("-", 1)
        a = int(head)
        graph.setdefault(a, set())
        for b_str in tail.split(","):
            b = int(b_str)
            graph[a].add(b)
            graph.setdefault(b, set()).add(a)
    return graph


def bfs(graph: dict[int, set[int]], start: int) -> dict[int, int]:
    dist = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for nxt in graph[node]:
            if nxt not in dist:
                dist[nxt] = dist[node] + 1
                queue.append(nxt)
    return dist


def middle_light(graph: dict[int, set[int]]) -> int:
    n = isqrt(len(graph))
    if n * n != len(graph):
        raise ValueError("lights do not form a square grid")
    corners = [node for node, nbrs in graph.items() if len(nbrs) == 2]
    if len(corners) != 4:
        raise ValueError(f"expected 4 corners, found {len(corners)}")
    dists = [bfs(graph, c) for c in corners]
    # The grid center is the unique light whose worst-case distance to any
    # corner is smallest (graph distance equals Manhattan distance in a grid).
    return min(graph, key=lambda node: max(d[node] for d in dists))


def solve(text: str) -> int:
    return middle_light(parse(text))


def main() -> None:
    path = Path(__file__).resolve().parents[3] / "inputs" / "day06" / "puzzle_input.txt"
    text = path.read_text() if len(sys.argv) < 2 else Path(sys.argv[1]).read_text()
    print(solve(text))


if __name__ == "__main__":
    main()


# ---- Part two -------------------------------------------------------------

def local_coords(graph: dict[int, set[int]]) -> dict[int, tuple[int, int]]:
    """Embed the grid in a local frame with a corner at (0, 0)."""
    n = isqrt(len(graph))
    corners = [node for node, nbrs in graph.items() if len(nbrs) == 2]
    origin = corners[0]
    d_origin = bfs(graph, origin)
    # Opposite-along-one-side corner at (n-1, 0); either choice is a valid frame.
    far = next(c for c in corners if c != origin and d_origin[c] == n - 1)
    d_far = bfs(graph, far)
    coords = {}
    for node in graph:
        x = (d_origin[node] - d_far[node] + n - 1) // 2
        y = d_origin[node] - x
        coords[node] = (x, y)
    return coords


def dihedral_transforms():
    for swap in (False, True):
        for sx in (1, -1):
            for sy in (1, -1):
                def t(p, swap=swap, sx=sx, sy=sy):
                    x, y = (p[1], p[0]) if swap else p
                    return (sx * x, sy * y)
                yield t


def solve_part2(text: str, anchors: dict[int, tuple[int, int]], query: int) -> tuple[int, int]:
    graph = parse(text)
    local = local_coords(graph)
    (a, ta), *rest = anchors.items()
    for transform in dihedral_transforms():
        ra = transform(local[a])
        shift = (ta[0] - ra[0], ta[1] - ra[1])

        def place(node):
            p = transform(local[node])
            return (p[0] + shift[0], p[1] + shift[1])

        if all(place(k) == v for k, v in rest):
            return place(query)
    raise ValueError("no orientation matches the anchors")


ANCHORS = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
QUERY = 2026


def main_part2() -> None:
    path = Path(__file__).resolve().parents[3] / "inputs" / "day06" / "puzzle_input.txt"
    print(solve_part2(path.read_text(), ANCHORS, QUERY))
