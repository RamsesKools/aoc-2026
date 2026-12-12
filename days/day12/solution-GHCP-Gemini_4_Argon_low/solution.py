from collections import deque
import heapq
from pathlib import Path


def parse_input(text: str) -> dict[str, tuple[list[str], list[str]]]:
    blocks = text.strip().split("\n\n\n")
    rooms = {}
    for b in blocks:
        lines = b.strip().split("\n")
        name = lines[0].split('"')[1]
        rest = [l for l in lines[1:] if l.strip()]
        k = len(rest) // 2
        rec = rest[:k]
        mun = rest[k:]
        rooms[name] = (rec, mun)
    return rooms


def mun_dists(mun: list[str]) -> dict[tuple[str, str], int]:
    k = len(mun)
    doors = {"U": (0, k // 2), "D": (k - 1, k // 2), "L": (k // 2, 0), "R": (k // 2, k - 1)}
    res = {}
    for d1, start in doors.items():
        q = deque([(start[0], start[1], 0)])
        vis = {start}
        while q:
            r, c, dist = q.popleft()
            for d2, end in doors.items():
                if (r, c) == end and d1 != d2:
                    res[(d1, d2)] = dist
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nr, nc = r + dr, c + dc
                if 0 <= nr < k and 0 <= nc < k and mun[nr][nc] == "." and (nr, nc) not in vis:
                    vis.add((nr, nc))
                    q.append((nr, nc, dist + 1))
    return res


def expand_level(
    rooms: dict[str, tuple[list[str], list[str]]],
    prev_dists: dict[str, dict[tuple[str, str], int]],
) -> dict[str, dict[tuple[str, str], int]]:
    new_dists = {}
    for name, (rec, _) in rooms.items():
        k = len(rec)
        adj = {}
        for r in range(k):
            for c in range(k):
                sub = rec[r][c]
                for (d1, d2), w in prev_dists[sub].items():
                    adj.setdefault((r, c, d1), []).append(((r, c, d2), w))
                if r > 0:
                    adj.setdefault((r, c, "U"), []).append(((r - 1, c, "D"), 1))
                if r < k - 1:
                    adj.setdefault((r, c, "D"), []).append(((r + 1, c, "U"), 1))
                if c > 0:
                    adj.setdefault((r, c, "L"), []).append(((r, c - 1, "R"), 1))
                if c < k - 1:
                    adj.setdefault((r, c, "R"), []).append(((r, c + 1, "L"), 1))
        mid = k // 2
        doors = {
            "U": (0, mid, "U"),
            "D": (k - 1, mid, "D"),
            "L": (mid, 0, "L"),
            "R": (mid, k - 1, "R"),
        }
        res = {}
        for d1, s_node in doors.items():
            pq = [(0, s_node)]
            dists = {s_node: 0}
            while pq:
                d, u = heapq.heappop(pq)
                if d > dists[u]:
                    continue
                for v, w in adj.get(u, []):
                    if d + w < dists.get(v, 10**30):
                        dists[v] = d + w
                        heapq.heappush(pq, (d + w, v))
            for d2, e_node in doors.items():
                if d1 != d2 and e_node in dists:
                    res[(d1, d2)] = dists[e_node]
        new_dists[name] = res
    return new_dists


def solve_part1(text: str, expansions: int = 8) -> int:
    rooms = parse_input(text)
    dists = {name: mun_dists(mun) for name, (_, mun) in rooms.items()}
    for _ in range(expansions + 1):
        dists = expand_level(rooms, dists)
    return dists["T"][("L", "R")]


if __name__ == "__main__":
    input_path = Path("inputs/day12/puzzle_input.txt")
    text = input_path.read_text()
    print(f"Part 1: {solve_part1(text)}")
