from collections import deque
import heapq
from pathlib import Path


def parse_input(text: str) -> dict[str, tuple[list[str], list[str]]]:
    rooms = {}
    for block in text.split("Room "):
        block = block.strip()
        if not block:
            continue
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        name = lines[0].split('"')[1]
        n = len(lines[1])
        rec = lines[1 : 1 + n]
        mun = lines[1 + n : 1 + 2 * n]
        rooms[name] = (rec, mun)
    return rooms


def compute_mundane_distances(mun: list[str]) -> dict[tuple[str, str], int]:
    n = len(mun)
    mid = n // 2
    pts = {"N": (0, mid), "S": (n - 1, mid), "W": (mid, 0), "E": (mid, n - 1)}
    dists = {}
    for k1, p1 in pts.items():
        q = deque([(p1[0], p1[1], 0)])
        vis = {p1}
        while q:
            r, c, d = q.popleft()
            for k2, p2 in pts.items():
                if (r, c) == p2 and k1 != k2:
                    dists[(k1, k2)] = d
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n and mun[nr][nc] == "." and (nr, nc) not in vis:
                    vis.add((nr, nc))
                    q.append((nr, nc, d + 1))
    return dists


def expand_level(
    rooms: dict[str, tuple[list[str], list[str]]],
    cur_lvl: dict[str, dict[tuple[str, str], int]],
) -> dict[str, dict[tuple[str, str], int]]:
    next_lvl = {}
    for name, (rec, _) in rooms.items():
        n = len(rec)
        mid = n // 2
        adj: dict[tuple[int, int, str], list[tuple[tuple[int, int, str], int]]] = {}
        for r in range(n):
            for c in range(n):
                sub = rec[r][c]
                for (d1, d2), w in cur_lvl[sub].items():
                    adj.setdefault((r, c, d1), []).append(((r, c, d2), w))
                if r > 0:
                    adj.setdefault((r, c, "N"), []).append(((r - 1, c, "S"), 1))
                if r < n - 1:
                    adj.setdefault((r, c, "S"), []).append(((r + 1, c, "N"), 1))
                if c > 0:
                    adj.setdefault((r, c, "W"), []).append(((r, c - 1, "E"), 1))
                if c < n - 1:
                    adj.setdefault((r, c, "E"), []).append(((r, c + 1, "W"), 1))

        pts = {
            "N": (0, mid, "N"),
            "S": (n - 1, mid, "S"),
            "W": (mid, 0, "W"),
            "E": (mid, n - 1, "E"),
        }
        dists = {}
        for k1, p1 in pts.items():
            pq = [(0, p1)]
            dist = {p1: 0}
            while pq:
                d, u = heapq.heappop(pq)
                if d > dist[u]:
                    continue
                for v, w in adj.get(u, ()):
                    nd = d + w
                    if nd < dist.get(v, 10**30):
                        dist[v] = nd
                        heapq.heappush(pq, (nd, v))
            for k2, p2 in pts.items():
                if k1 != k2 and p2 in dist:
                    dists[(k1, k2)] = dist[p2]
        next_lvl[name] = dists
    return next_lvl


def solve_part1(text: str, expansions: int = 8) -> int:
    rooms = parse_input(text)
    cur_lvl = {name: compute_mundane_distances(mun) for name, (_, mun) in rooms.items()}
    for _ in range(expansions + 1):
        cur_lvl = expand_level(rooms, cur_lvl)
    return cur_lvl["T"][("W", "E")]


if __name__ == "__main__":
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day12" / "puzzle_input.txt"
    text = input_path.read_text()
    print(f"Part 1: {solve_part1(text, 8)}")
