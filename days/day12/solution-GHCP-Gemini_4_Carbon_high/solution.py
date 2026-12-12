from __future__ import annotations

from collections import deque
import heapq
from pathlib import Path
import re

DIRS = ("U", "D", "L", "R")
DIR_INDEX = {d: i for i, d in enumerate(DIRS)}


def parse_schematic(text: str) -> dict[str, tuple[list[str], list[str]]]:
    rooms: dict[str, tuple[list[str], list[str]]] = {}
    chunks = re.split(r'Room "(.)":\s*\n', text.strip())[1:]
    for i in range(0, len(chunks), 2):
        name = chunks[i]
        rec_block, mun_block = chunks[i + 1].strip().split("\n\n")
        rooms[name] = (rec_block.splitlines(), mun_block.splitlines())
    return rooms


def mundane_door_distances(mun: list[str]) -> dict[tuple[int, int], int]:
    h, w = len(mun), len(mun[0])
    assert h == w and h % 2 == 1
    mid = h // 2

    top_open = [c for c in range(w) if mun[0][c] == "."]
    bot_open = [c for c in range(w) if mun[h - 1][c] == "."]
    left_open = [r for r in range(h) if mun[r][0] == "."]
    right_open = [r for r in range(h) if mun[r][w - 1] == "."]
    assert top_open == [mid] and bot_open == [mid]
    assert left_open == [mid] and right_open == [mid]

    doors = [(0, mid), (h - 1, mid), (mid, 0), (mid, w - 1)]
    door_at = {pos: idx for idx, pos in enumerate(doors)}

    dists: dict[tuple[int, int], int] = {}
    for d1, start in enumerate(doors):
        q = deque([(start[0], start[1], 0)])
        seen = {start}
        while q:
            r, c, dist = q.popleft()
            d2 = door_at.get((r, c))
            if d2 is not None and d2 != d1:
                dists[(d1, d2)] = dist
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < h and 0 <= nc < w and mun[nr][nc] == "." and (nr, nc) not in seen:
                    seen.add((nr, nc))
                    q.append((nr, nc, dist + 1))
    return dists


def lift_level(
    rooms: dict[str, tuple[list[str], list[str]]],
    sub_dists: dict[str, dict[tuple[int, int], int]],
) -> dict[str, dict[tuple[int, int], int]]:
    next_dists: dict[str, dict[tuple[int, int], int]] = {}

    for name, (rec, _) in rooms.items():
        n = len(rec)
        assert n == len(rec[0]) and n % 2 == 1
        mid = n // 2
        total_nodes = n * n * 4
        adj: list[list[tuple[int, int]]] = [[] for _ in range(total_nodes)]

        for r in range(n):
            row = rec[r]
            for c in range(n):
                base = (r * n + c) * 4
                for (d1, d2), w in sub_dists[row[c]].items():
                    adj[base + d1].append((base + d2, w))
                if r > 0:
                    adj[base + 0].append((((r - 1) * n + c) * 4 + 1, 1))
                if r + 1 < n:
                    adj[base + 1].append((((r + 1) * n + c) * 4 + 0, 1))
                if c > 0:
                    adj[base + 2].append(((r * n + (c - 1)) * 4 + 3, 1))
                if c + 1 < n:
                    adj[base + 3].append(((r * n + (c + 1)) * 4 + 2, 1))

        mid_doors = [
            (0 * n + mid) * 4 + 0,
            ((n - 1) * n + mid) * 4 + 1,
            (mid * n + 0) * 4 + 2,
            (mid * n + (n - 1)) * 4 + 3,
        ]
        mid_set = set(mid_doors)

        outer_nodes: set[int] = set()
        for i in range(n):
            outer_nodes.add((0 * n + i) * 4 + 0)
            outer_nodes.add(((n - 1) * n + i) * 4 + 1)
            outer_nodes.add((i * n + 0) * 4 + 2)
            outer_nodes.add((i * n + (n - 1)) * 4 + 3)

        # Verify that no non-center outer doorway connects to any other outer doorway.
        visited = bytearray(total_nodes)
        for node in outer_nodes - mid_set:
            if visited[node]:
                continue
            visited[node] = 1
            stack = [node]
            outer_hits = 0
            while stack:
                u = stack.pop()
                if u in outer_nodes:
                    outer_hits += 1
                    if outer_hits > 1:
                        raise AssertionError(f"Non-center outer doorway leak in room {name}")
                for v, _ in adj[u]:
                    if not visited[v]:
                        visited[v] = 1
                        stack.append(v)

        room_res: dict[tuple[int, int], int] = {}
        inf = 1 << 62
        for d1, start in enumerate(mid_doors):
            dist = [inf] * total_nodes
            dist[start] = 0
            pq = [(0, start)]
            while pq:
                d, u = heapq.heappop(pq)
                if d > dist[u]:
                    continue
                for v, w in adj[u]:
                    nd = d + w
                    if nd < dist[v]:
                        dist[v] = nd
                        heapq.heappush(pq, (nd, v))
            for d2, end in enumerate(mid_doors):
                if d1 != d2 and dist[end] < inf:
                    room_res[(d1, d2)] = dist[end]

        next_dists[name] = room_res

    return next_dists


def solve_part1(text: str, expansions: int = 8) -> int:
    rooms = parse_schematic(text)
    dists = {name: mundane_door_distances(mun) for name, (_, mun) in rooms.items()}
    for _ in range(expansions + 1):
        dists = lift_level(rooms, dists)
    return dists["T"][(DIR_INDEX["L"], DIR_INDEX["R"])]


EXAMPLE = """\
Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##
"""


def self_test() -> None:
    assert solve_part1(EXAMPLE, expansions=0) == 40
    assert solve_part1(EXAMPLE, expansions=8) == 19472200


def main() -> None:
    self_test()
    repo_root = Path(__file__).resolve().parents[3]
    puzzle_input = (repo_root / "inputs" / "day12" / "puzzle_input.txt").read_text()
    print(f"Part 1: {solve_part1(puzzle_input)}")


if __name__ == "__main__":
    main()
