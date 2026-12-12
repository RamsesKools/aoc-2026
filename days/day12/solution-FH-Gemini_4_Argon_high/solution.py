import heapq
import re
from collections import deque
from pathlib import Path


def parse_input(text: str) -> dict[str, tuple[list[str], list[str]]]:
    parts = re.split(r'Room "(.)":\n\n', text.strip())
    rooms = {}
    for i in range(1, len(parts), 2):
        name = parts[i]
        grids = parts[i + 1].strip().split("\n\n")
        rec = grids[0].splitlines()
        mun = grids[1].splitlines()
        rooms[name] = (rec, mun)
    return rooms


def get_base_dists(
    rooms: dict[str, tuple[list[str], list[str]]],
) -> dict[str, dict[tuple[str, str], int]]:
    base = {}
    for name, (_, mun) in rooms.items():
        n = len(mun)
        mid = n // 2
        ports = {
            "U": (0, mid),
            "D": (n - 1, mid),
            "L": (mid, 0),
            "R": (mid, n - 1),
        }
        dists = {}
        for pname, start in ports.items():
            q = deque([(start[0], start[1], 0)])
            vis = {start}
            while q:
                r, c, d = q.popleft()
                for p2, pos2 in ports.items():
                    if (r, c) == pos2:
                        dists[(pname, p2)] = d
                for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    nr, nc = r + dr, c + dc
                    if (
                        0 <= nr < n
                        and 0 <= nc < n
                        and mun[nr][nc] == "."
                        and (nr, nc) not in vis
                    ):
                        vis.add((nr, nc))
                        q.append((nr, nc, d + 1))
        base[name] = dists
    return base


def step_dp(
    rooms: dict[str, tuple[list[str], list[str]]],
    cur_dists: dict[str, dict[tuple[str, str], int]],
) -> dict[str, dict[tuple[str, str], int]]:
    nxt_dists = {}
    for name, (rec, _) in rooms.items():
        n = len(rec)
        mid = n // 2
        outer_ports = {
            "U": (0, mid, "U"),
            "D": (n - 1, mid, "D"),
            "L": (mid, 0, "L"),
            "R": (mid, n - 1, "R"),
        }
        res = {}
        for p1, start_node in outer_ports.items():
            pq = [(0, start_node)]
            best = {start_node: 0}
            while pq:
                d, u = heapq.heappop(pq)
                if d > best[u]:
                    continue
                r, c, side = u
                rm = rec[r][c]
                for (s1, s2), w in cur_dists[rm].items():
                    if s1 == side:
                        v = (r, c, s2)
                        if d + w < best.get(v, 10**30):
                            best[v] = d + w
                            heapq.heappush(pq, (d + w, v))
                if side == "U" and r > 0:
                    v = (r - 1, c, "D")
                elif side == "D" and r < n - 1:
                    v = (r + 1, c, "U")
                elif side == "L" and c > 0:
                    v = (r, c - 1, "R")
                elif side == "R" and c < n - 1:
                    v = (r, c + 1, "L")
                else:
                    v = None
                if v is not None:
                    if d + 1 < best.get(v, 10**30):
                        best[v] = d + 1
                        heapq.heappush(pq, (d + 1, v))
            for p2, end_node in outer_ports.items():
                if end_node in best:
                    res[(p1, p2)] = best[end_node]
        nxt_dists[name] = res
    return nxt_dists


def solve_part1(text: str, expansions: int = 8) -> int:
    rooms = parse_input(text)
    dists = get_base_dists(rooms)
    for _ in range(expansions + 1):
        dists = step_dp(rooms, dists)
    return dists["T"][("L", "R")]


if __name__ == "__main__":
    input_path = Path("inputs/day12/puzzle_input.txt")
    text = input_path.read_text()
    ans1 = solve_part1(text, 8)
    print(f"Part 1: {ans1}")
