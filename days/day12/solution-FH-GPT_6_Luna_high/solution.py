from collections import deque
from heapq import heappop, heappush
from pathlib import Path
import re

INPUT = Path(__file__).resolve().parents[3] / "inputs/day12/puzzle_input.txt"
INF = 10**30
DELTA = ((-1, 0), (0, 1), (1, 0), (0, -1))
OPPOSITE = (2, 3, 0, 1)


def parse_rooms(text):
    rooms = {}
    for match in re.finditer(r'^Room "([^"]+)":\s*\n(.*?)(?=^Room |\Z)', text, re.M | re.S):
        rows = [line.strip() for line in match.group(2).splitlines() if line.strip()]
        if len(rows) % 2:
            raise ValueError(f"Invalid diagrams for {match.group(1)}")
        n = len(rows) // 2
        recursive, floor = rows[:n], rows[n:]
        if any(len(row) != n for row in recursive + floor):
            raise ValueError(f"Non-square room {match.group(1)}")
        rooms[match.group(1)] = (recursive, floor)
    return rooms


def center_floor_matrix(rows):
    n = len(rows)
    middle = n // 2
    points = ((0, middle), (middle, n - 1), (n - 1, middle), (middle, 0))
    result = []
    for start in points:
        dist = {start: 0}
        q = deque([start])
        while q:
            r, c = q.popleft()
            for dr, dc in DELTA:
                nr, nc = r + dr, c + dc
                if (0 <= nr < n and 0 <= nc < n and rows[nr][nc] == "."
                        and (nr, nc) not in dist):
                    dist[nr, nc] = dist[r, c] + 1
                    q.append((nr, nc))
        result.append([dist.get(point, INF) for point in points])
    return result


def center_expand(name, rooms, matrices):
    grid = rooms[name][0]
    n = len(grid)
    count = n * n * 4
    graph = [[] for _ in range(count)]

    def node(r, c, side):
        return (r * n + c) * 4 + side

    for r in range(n):
        for c in range(n):
            mat = matrices[grid[r][c]]
            for a in range(4):
                for b in range(4):
                    if a != b and mat[a][b] < INF:
                        graph[node(r, c, a)].append((node(r, c, b), mat[a][b]))
            for side, (dr, dc) in enumerate(DELTA):
                rr, cc = r + dr, c + dc
                if 0 <= rr < n and 0 <= cc < n:
                    graph[node(r, c, side)].append((node(rr, cc, OPPOSITE[side]), 1))

    mid = n // 2
    terminals = (node(0, mid, 0), node(mid, n - 1, 1),
                 node(n - 1, mid, 2), node(mid, 0, 3))
    result = []
    for source in terminals:
        dist = [INF] * count
        dist[source] = 0
        heap = [(0, source)]
        while heap:
            cost, here = heappop(heap)
            if cost != dist[here]:
                continue
            for there, weight in graph[here]:
                candidate = cost + weight
                if candidate < dist[there]:
                    dist[there] = candidate
                    heappush(heap, (candidate, there))
        result.append([dist[goal] for goal in terminals])
    return result


def solve(text):
    rooms = parse_rooms(text)
    matrices = {name: center_floor_matrix(floor) for name, (_, floor) in rooms.items()}
    # Eight recursive expansions, plus the final mundane deployment.
    for _ in range(9):
        matrices = {name: center_expand(name, rooms, matrices) for name in rooms}
    return matrices["T"][3][1]


def test_sample():
    raw = {
        "T": ("92tt9\n2929t\nTTt2T\nttt29\n99t9t", "##.##\n##..#\n..#..\n#...#\n##.##"),
        "t": ("t9tt9\n9t2tt\nt9t9t\ntt22t\n9tt29", "##.##\n##..#\n..#..\n#..##\n##.##"),
        "9": ("92229\nttt9t\nt2ttt\nt9t29\n9tt9t", "##.##\n###.#\n..#..\n#.###\n##.##"),
        "2": ("92299\n222t2\n222t2\n9t222\n29229", "##.##\n#..##\n..#..\n##..#\n##.##"),
    }
    rooms = {k: (rec.splitlines(), floor.splitlines()) for k, (rec, floor) in raw.items()}
    matrices = {k: center_floor_matrix(floor) for k, (_, floor) in rooms.items()}
    # The example's eight recursive expansions, followed by its final floor map.
    for _ in range(9):
        matrices = {k: center_expand(k, rooms, matrices) for k in rooms}
    assert matrices["T"][3][1] == 19_472_200, matrices["T"][3][1]


if __name__ == "__main__":
    test_sample()
    print(solve(INPUT.read_text()))
