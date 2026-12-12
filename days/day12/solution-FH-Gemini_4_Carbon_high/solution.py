from __future__ import annotations

from collections import defaultdict, deque
import heapq
from pathlib import Path
import re
import sys

DIRS = ("N", "S", "W", "E")


def parse_schematic(text: str) -> dict[str, tuple[list[str], list[str]]]:
    blocks = re.split(r"\n\s*\n(?=Room )", text.strip())
    rooms: dict[str, tuple[list[str], list[str]]] = {}
    for block in blocks:
        parts = block.strip().split("\n\n")
        if len(parts) != 3:
            raise ValueError(f"Unexpected room block format: {parts[0]!r}")
        name = parts[0].strip().split('"')[1]
        rec_grid = parts[1].strip().splitlines()
        mun_grid = parts[2].strip().splitlines()
        rooms[name] = (rec_grid, mun_grid)
    return rooms


def mundane_door_graph(mun_grid: list[str]) -> dict[str, dict[str, int]]:
    size = len(mun_grid)
    mid = size // 2
    doors = {
        "N": (0, mid),
        "S": (size - 1, mid),
        "W": (mid, 0),
        "E": (mid, size - 1),
    }

    for c in range(size):
        if (mun_grid[0][c] == ".") != (c == mid):
            raise ValueError("Unexpected top border doorway layout")
        if (mun_grid[size - 1][c] == ".") != (c == mid):
            raise ValueError("Unexpected bottom border doorway layout")
    for r in range(size):
        if (mun_grid[r][0] == ".") != (r == mid):
            raise ValueError("Unexpected left border doorway layout")
        if (mun_grid[r][size - 1] == ".") != (r == mid):
            raise ValueError("Unexpected right border doorway layout")

    res: dict[str, dict[str, int]] = {d: {} for d in DIRS}
    for d1, start in doors.items():
        if mun_grid[start[0]][start[1]] != ".":
            continue
        q = deque([(start[0], start[1], 0)])
        seen = {start}
        while q:
            r, c, dist = q.popleft()
            for d2, target in doors.items():
                if (r, c) == target and d1 != d2:
                    res[d1][d2] = dist
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if (
                    0 <= nr < size
                    and 0 <= nc < size
                    and mun_grid[nr][nc] == "."
                    and (nr, nc) not in seen
                ):
                    seen.add((nr, nc))
                    q.append((nr, nc, dist + 1))
    return res


def build_room_adj(
    rec_grid: list[str],
    sub_graphs: dict[str, dict[str, dict[str, int]]],
) -> defaultdict[tuple[int, int, str], list[tuple[tuple[int, int, str], int]]]:
    k = len(rec_grid)
    adj: defaultdict[tuple[int, int, str], list[tuple[tuple[int, int, str], int]]] = (
        defaultdict(list)
    )
    for r in range(k):
        for c in range(k):
            sub = rec_grid[r][c]
            for d1, edges in sub_graphs[sub].items():
                u = (r, c, d1)
                for d2, w in edges.items():
                    adj[u].append(((r, c, d2), w))
            if r > 0:
                adj[(r, c, "N")].append(((r - 1, c, "S"), 1))
            if r < k - 1:
                adj[(r, c, "S")].append(((r + 1, c, "N"), 1))
            if c > 0:
                adj[(r, c, "W")].append(((r, c - 1, "E"), 1))
            if c < k - 1:
                adj[(r, c, "E")].append(((r, c + 1, "W"), 1))
    return adj


def expand_level(
    rooms: dict[str, tuple[list[str], list[str]]],
    cur_graphs: dict[str, dict[str, dict[str, int]]],
) -> dict[str, dict[str, dict[str, int]]]:
    next_graphs: dict[str, dict[str, dict[str, int]]] = {}
    for name, (rec_grid, _) in rooms.items():
        k = len(rec_grid)
        mid = k // 2
        adj = build_room_adj(rec_grid, cur_graphs)

        outer_nodes: dict[tuple[int, int, str], tuple[str, int]] = {}
        for idx in range(k):
            outer_nodes[(0, idx, "N")] = ("N", idx)
            outer_nodes[(k - 1, idx, "S")] = ("S", idx)
            outer_nodes[(idx, 0, "W")] = ("W", idx)
            outer_nodes[(idx, k - 1, "E")] = ("E", idx)

        res: dict[str, dict[str, int]] = {d: {} for d in DIRS}
        for start_node, (side1, idx1) in outer_nodes.items():
            if not adj[start_node]:
                continue
            dist = {start_node: 0}
            pq = [(0, start_node)]
            while pq:
                d, u = heapq.heappop(pq)
                if d > dist[u]:
                    continue
                if u in outer_nodes and u != start_node:
                    side2, idx2 = outer_nodes[u]
                    if idx1 != mid or idx2 != mid:
                        raise ValueError(
                            f"Off-center outer doorway active in room {name}: "
                            f"{(side1, idx1)} -> {(side2, idx2)}"
                        )
                    if side2 not in res[side1] or d < res[side1][side2]:
                        res[side1][side2] = d
                for v, w in adj[u]:
                    nd = d + w
                    if nd < dist.get(v, 10**30):
                        dist[v] = nd
                        heapq.heappush(pq, (nd, v))
        next_graphs[name] = res
    return next_graphs


def solve_part1(
    rooms: dict[str, tuple[list[str], list[str]]],
    expansions: int = 8,
    root_room: str = "T",
) -> int:
    cur_graphs = {
        name: mundane_door_graph(mun_grid) for name, (_, mun_grid) in rooms.items()
    }
    for _ in range(expansions):
        cur_graphs = expand_level(rooms, cur_graphs)

    rec_grid = rooms[root_room][0]
    k = len(rec_grid)
    adj = build_room_adj(rec_grid, cur_graphs)

    dist: dict[tuple[int, int, str], int] = {}
    pq: list[tuple[int, int, int, str]] = []
    for r in range(k):
        start = (r, 0, "W")
        dist[start] = 0
        heapq.heappush(pq, (0, r, 0, "W"))

    while pq:
        d, r, c, side = heapq.heappop(pq)
        u = (r, c, side)
        if d > dist[u]:
            continue
        if c == k - 1 and side == "E":
            return d
        for v, w in adj[u]:
            nd = d + w
            if nd < dist.get(v, 10**30):
                dist[v] = nd
                heapq.heappush(pq, (nd, v[0], v[1], v[2]))

    raise RuntimeError("No path found from leftmost column to rightmost column")


def main() -> None:
    input_path = (
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else Path("inputs/day12/puzzle_input.txt")
    )
    rooms = parse_schematic(input_path.read_text())
    ans1 = solve_part1(rooms, expansions=8, root_room="T")
    print(f"Part 1: {ans1}")


if __name__ == "__main__":
    main()
