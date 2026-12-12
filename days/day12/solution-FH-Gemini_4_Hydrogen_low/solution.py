from collections import deque
import heapq
from pathlib import Path

INF = 10**18


def parse_input(text: str):
    blocks = text.strip().split("\n\nRoom ")
    rooms = {}
    for b in blocks:
        lines = b.splitlines()
        name = lines[0].split('"')[1]
        # Find the two grids separated by blank lines
        rest = "\n".join(lines[1:]).strip().split("\n\n")
        rec = rest[0].splitlines()
        mun = rest[1].splitlines()
        rooms[name] = (rec, mun)
    return rooms


def solve_part1(text: str) -> int:
    rooms = parse_input(text)
    G = len(next(iter(rooms.values()))[0])

    # Level 0: mundane rooms
    dist = {}
    for name, (rec, mun) in rooms.items():
        top_c = next(i for i, c in enumerate(mun[0]) if c == ".")
        bot_c = next(i for i, c in enumerate(mun[-1]) if c == ".")
        left_r = next(i for i, r in enumerate(mun) if r[0] == ".")
        right_r = next(i for i, r in enumerate(mun) if r[-1] == ".")
        ports = {
            "N": (0, top_c),
            "S": (G - 1, bot_c),
            "W": (left_r, 0),
            "E": (right_r, G - 1),
        }
        d = {p: {} for p in ports}
        for p1, start in ports.items():
            q = deque([(start[0], start[1], 0)])
            vis = {start: 0}
            while q:
                r, c, dst = q.popleft()
                for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < G and 0 <= nc < G and mun[nr][nc] == "." and (nr, nc) not in vis:
                        vis[(nr, nc)] = dst + 1
                        q.append((nr, nc, dst + 1))
            for p2, end in ports.items():
                d[p1][p2] = vis.get(end, INF)
        dist[name] = d

    def step(cur_dist):
        new_dist = {}
        for name, (rec, _) in rooms.items():
            d = {p: {} for p in "NSWE"}
            for p1 in "NSWE":
                pq = []
                best = {}
                if p1 == "N":
                    for c in range(G):
                        pq.append((0, 0, c, "N"))
                        best[(0, c, "N")] = 0
                elif p1 == "S":
                    for c in range(G):
                        pq.append((0, G - 1, c, "S"))
                        best[(G - 1, c, "S")] = 0
                elif p1 == "W":
                    for r in range(G):
                        pq.append((0, r, 0, "W"))
                        best[(r, 0, "W")] = 0
                elif p1 == "E":
                    for r in range(G):
                        pq.append((0, r, G - 1, "E"))
                        best[(r, G - 1, "E")] = 0
                heapq.heapify(pq)
                while pq:
                    cost, r, c, port = heapq.heappop(pq)
                    if cost > best.get((r, c, port), INF):
                        continue
                    sub = rec[r][c]
                    for nport in "NSWE":
                        ncost = cost + cur_dist[sub][port][nport]
                        if ncost < best.get((r, c, nport), INF):
                            best[(r, c, nport)] = ncost
                            heapq.heappush(pq, (ncost, r, c, nport))
                    nr, nc, nport = r, c, None
                    if port == "N" and r > 0:
                        nr, nc, nport = r - 1, c, "S"
                    elif port == "S" and r < G - 1:
                        nr, nc, nport = r + 1, c, "N"
                    elif port == "W" and c > 0:
                        nr, nc, nport = r, c - 1, "E"
                    elif port == "E" and c < G - 1:
                        nr, nc, nport = r, c + 1, "W"
                    if nport is not None:
                        ncost = cost + 1
                        if ncost < best.get((nr, nc, nport), INF):
                            best[(nr, nc, nport)] = ncost
                            heapq.heappush(pq, (ncost, nr, nc, nport))
                d[p1]["N"] = min(best.get((0, c, "N"), INF) for c in range(G))
                d[p1]["S"] = min(best.get((G - 1, c, "S"), INF) for c in range(G))
                d[p1]["W"] = min(best.get((r, 0, "W"), INF) for r in range(G))
                d[p1]["E"] = min(best.get((r, G - 1, "E"), INF) for r in range(G))
            new_dist[name] = d
        return new_dist

    # 8 recursive expansions + 1 final mundane deployment = 9 steps
    for _ in range(9):
        dist = step(dist)

    return dist["T"]["W"]["E"]


if __name__ == "__main__":
    input_path = Path("inputs/day12/puzzle_input.txt")
    text = input_path.read_text()
    print("Part 1:", solve_part1(text))
