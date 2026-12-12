from collections import deque
import heapq
from pathlib import Path


def parse_input(text: str) -> dict[str, tuple[list[str], list[str]]]:
    rooms = {}
    for block in text.strip().split('Room "'):
        if not block.strip():
            continue
        name = block[0]
        parts = block.strip().split("\n\n")
        rec = parts[1].splitlines()
        mun = parts[2].splitlines()
        rooms[name] = (rec, mun)
    return rooms


def mundane_dists(mun: list[str]) -> dict[tuple[str, str], int]:
    n = len(mun)
    m = n // 2
    ports = {"U": (0, m), "D": (n - 1, m), "L": (m, 0), "R": (m, n - 1)}
    res = {}
    for pname, start in ports.items():
        if mun[start[0]][start[1]] != ".":
            continue
        q = deque([(start[0], start[1], 0)])
        vis = {start}
        while q:
            r, c, d = q.popleft()
            for pname2, end in ports.items():
                if (r, c) == end:
                    res[(pname, pname2)] = d
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n and mun[nr][nc] == "." and (nr, nc) not in vis:
                    vis.add((nr, nc))
                    q.append((nr, nc, d + 1))
    return res


def expand_dists(
    rooms: dict[str, tuple[list[str], list[str]]],
    prev_dists: dict[str, dict[tuple[str, str], int]],
) -> dict[str, dict[tuple[str, str], int]]:
    new_dists = {}
    for name, (rec, _) in rooms.items():
        n = len(rec)
        m = n // 2
        outer_ports = {
            "U": (0, m, "U"),
            "D": (n - 1, m, "D"),
            "L": (m, 0, "L"),
            "R": (m, n - 1, "R"),
        }
        res = {}
        for pname, start in outer_ports.items():
            pq = [(0, start)]
            best = {start: 0}
            while pq:
                d, u = heapq.heappop(pq)
                if d > best[u]:
                    continue
                for pname2, end in outer_ports.items():
                    if u == end:
                        res[(pname, pname2)] = d
                r, c, side = u
                sub_d = prev_dists[rec[r][c]]
                for side2 in ("U", "D", "L", "R"):
                    if (side, side2) in sub_d:
                        nd = d + sub_d[(side, side2)]
                        v = (r, c, side2)
                        if nd < best.get(v, 10**30):
                            best[v] = nd
                            heapq.heappush(pq, (nd, v))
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
                    nd = d + 1
                    if nd < best.get(v, 10**30):
                        best[v] = nd
                        heapq.heappush(pq, (nd, v))
        new_dists[name] = res
    return new_dists


def solve_part1(text: str, expansions: int = 8) -> int:
    rooms = parse_input(text)
    cur = {name: mundane_dists(mun) for name, (_, mun) in rooms.items()}
    for _ in range(expansions + 1):
        cur = expand_dists(rooms, cur)
    return cur["T"][("L", "R")]


if __name__ == "__main__":
    input_path = Path("inputs/day12/puzzle_input.txt")
    text = input_path.read_text()
    ans1 = solve_part1(text, 8)
    print(f"Part 1: {ans1}")
