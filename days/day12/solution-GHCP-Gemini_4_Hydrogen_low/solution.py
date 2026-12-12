from collections import deque
import heapq
from pathlib import Path


def parse_input(text: str):
    rooms = {}
    for block in text.strip().split("\n\n\n"):
        lines = block.strip().splitlines()
        name = lines[0].split('"')[1]
        n = len(lines[2])
        rec = lines[2 : 2 + n]
        mun = lines[3 + n : 3 + 2 * n]
        rooms[name] = (rec, mun, n)
    return rooms


def bfs_mundane(mun, n):
    mid = n // 2
    ports = {"N": (0, mid), "S": (n - 1, mid), "W": (mid, 0), "E": (mid, n - 1)}
    dist = {}
    for p1, start in ports.items():
        q = deque([(start[0], start[1], 0)])
        seen = {start}
        d = {p1: 0}
        while q:
            r, c, steps = q.popleft()
            for p2, pos in ports.items():
                if (r, c) == pos:
                    d[p2] = steps
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n and mun[nr][nc] == "." and (nr, nc) not in seen:
                    seen.add((nr, nc))
                    q.append((nr, nc, steps + 1))
        dist[p1] = d
    return dist


def solve(text: str, expansions: int = 8) -> int:
    rooms = parse_input(text)
    dists = {name: bfs_mundane(mun, n) for name, (_, mun, n) in rooms.items()}

    for _ in range(expansions + 1):
        new_dists = {}
        for name, (rec, _, n) in rooms.items():
            nd = {}
            for side in ("N", "S", "W", "E"):
                pq = []
                best = {}
                if side == "N":
                    starts = [(0, c, "N") for c in range(n)]
                elif side == "S":
                    starts = [(n - 1, c, "S") for c in range(n)]
                elif side == "W":
                    starts = [(r, 0, "W") for r in range(n)]
                else:
                    starts = [(r, n - 1, "E") for r in range(n)]

                for s in starts:
                    best[s] = 0
                    heapq.heappush(pq, (0, s))

                side_dist = {}
                while pq:
                    d, (r, c, p) = heapq.heappop(pq)
                    if d > best[(r, c, p)]:
                        continue
                    if r == 0 and p == "N" and "N" not in side_dist:
                        side_dist["N"] = d
                    if r == n - 1 and p == "S" and "S" not in side_dist:
                        side_dist["S"] = d
                    if c == 0 and p == "W" and "W" not in side_dist:
                        side_dist["W"] = d
                    if c == n - 1 and p == "E" and "E" not in side_dist:
                        side_dist["E"] = d
                    if len(side_dist) == 4:
                        break

                    sub = rec[r][c]
                    for p2, w in dists[sub][p].items():
                        nxt = (r, c, p2)
                        nd_val = d + w
                        if nxt not in best or nd_val < best[nxt]:
                            best[nxt] = nd_val
                            heapq.heappush(pq, (nd_val, nxt))

                    nbr = None
                    if p == "N" and r > 0:
                        nbr = (r - 1, c, "S")
                    elif p == "S" and r < n - 1:
                        nbr = (r + 1, c, "N")
                    elif p == "W" and c > 0:
                        nbr = (r, c - 1, "E")
                    elif p == "E" and c < n - 1:
                        nbr = (r, c + 1, "W")
                    if nbr is not None:
                        nd_val = d + 1
                        if nbr not in best or nd_val < best[nbr]:
                            best[nbr] = nd_val
                            heapq.heappush(pq, (nd_val, nbr))
                nd[side] = side_dist
            new_dists[name] = nd
        dists = new_dists

    return dists["T"]["W"]["E"]


def main():
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day12" / "puzzle_input.txt"
    text = input_path.read_text()
    print("Part 1:", solve(text, 8))


if __name__ == "__main__":
    main()
