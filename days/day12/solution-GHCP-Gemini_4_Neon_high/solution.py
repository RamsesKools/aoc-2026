from collections import deque
import heapq
from pathlib import Path

EXAMPLE_INPUT = """\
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


def parse_rooms(text: str) -> dict[str, tuple[list[str], list[str]]]:
    rooms: dict[str, tuple[list[str], list[str]]] = {}
    for block in text.strip().split("Room ")[1:]:
        lines = [line.strip() for line in block.strip().splitlines() if line.strip()]
        name = lines[0].split('"')[1]
        n = len(lines[1])
        rec = lines[1 : 1 + n]
        mun = lines[1 + n : 1 + 2 * n]
        assert len(rec) == n and len(mun) == n
        rooms[name] = (rec, mun)
    return rooms


def bfs_grid(grid: list[str], start: tuple[int, int]) -> dict[tuple[int, int], int]:
    h, w = len(grid), len(grid[0])
    dist = {start: 0}
    q = deque([start])
    while q:
        r, c = q.popleft()
        d = dist[(r, c)] + 1
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < h and 0 <= nc < w and grid[nr][nc] == "." and (nr, nc) not in dist:
                dist[(nr, nc)] = d
                q.append((nr, nc))
    return dist


def compute_mundane_distances(
    rooms: dict[str, tuple[list[str], list[str]]],
) -> dict[str, dict[tuple[str, str], int]]:
    dists: dict[str, dict[tuple[str, str], int]] = {}
    for name, (_, mun) in rooms.items():
        h, w = len(mun), len(mun[0])
        n_open = [(0, c) for c in range(w) if mun[0][c] == "."]
        s_open = [(h - 1, c) for c in range(w) if mun[h - 1][c] == "."]
        w_open = [(r, 0) for r in range(h) if mun[r][0] == "."]
        e_open = [(r, w - 1) for r in range(h) if mun[r][w - 1] == "."]
        assert len(n_open) == len(s_open) == len(w_open) == len(e_open) == 1
        pts = {"N": n_open[0], "S": s_open[0], "W": w_open[0], "E": e_open[0]}
        d: dict[tuple[str, str], int] = {}
        for k1, p1 in pts.items():
            b = bfs_grid(mun, p1)
            for k2, p2 in pts.items():
                if k1 < k2 and p2 in b:
                    d[(k1, k2)] = b[p2]
        dists[name] = d
    return dists


def solve_part1(text: str, expansions: int = 8) -> int:
    rooms = parse_rooms(text)
    n = len(next(iter(rooms.values()))[0])
    mid = n // 2
    dists = compute_mundane_distances(rooms)

    # 0 expansions = 1 level of recursive grid over mundane rooms
    for level in range(1, expansions + 2):
        new_dists: dict[str, dict[tuple[str, str], int]] = {}
        center_ports = {
            "N": (0, mid, "N"),
            "S": (n - 1, mid, "S"),
            "W": (mid, 0, "W"),
            "E": (mid, n - 1, "E"),
        }
        center_set = set(center_ports.values())
        borders = (
            [(0, c, "N") for c in range(n)]
            + [(n - 1, c, "S") for c in range(n)]
            + [(r, 0, "W") for r in range(n)]
            + [(r, n - 1, "E") for r in range(n)]
        )
        border_set = set(borders)

        for name, (rec, _) in rooms.items():
            adj: dict[tuple[int, int, str], list[tuple[tuple[int, int, str], int]]] = {}
            for r in range(n):
                for c in range(n):
                    ch = rec[r][c]
                    for (a, b), w in dists[ch].items():
                        u, v = (r, c, a), (r, c, b)
                        adj.setdefault(u, []).append((v, w))
                        adj.setdefault(v, []).append((u, w))
                    if c + 1 < n:
                        u, v = (r, c, "E"), (r, c + 1, "W")
                        adj.setdefault(u, []).append((v, 1))
                        adj.setdefault(v, []).append((u, 1))
                    if r + 1 < n:
                        u, v = (r, c, "S"), (r + 1, c, "N")
                        adj.setdefault(u, []).append((v, 1))
                        adj.setdefault(v, []).append((u, 1))

            # Verify no non-center border port connects to any other border port
            seen: set[tuple[int, int, str]] = set()
            for p in borders:
                if p in seen:
                    continue
                q = deque([p])
                seen.add(p)
                comp = []
                while q:
                    u = q.popleft()
                    if u in border_set:
                        comp.append(u)
                    for v, _ in adj.get(u, ()):
                        if v not in seen:
                            seen.add(v)
                            q.append(v)
                if len(comp) > 1:
                    for x in comp:
                        assert x in center_set, (
                            f"Non-center border port {x} connected at level {level} in room {name}"
                        )

            d: dict[tuple[str, str], int] = {}
            for k1, s in center_ports.items():
                dist_map = {s: 0}
                pq = [(0, s)]
                while pq:
                    du, u = heapq.heappop(pq)
                    if du > dist_map[u]:
                        continue
                    for v, w in adj.get(u, ()):
                        nd = du + w
                        if nd < dist_map.get(v, 10**30):
                            dist_map[v] = nd
                            heapq.heappush(pq, (nd, v))
                for k2, t in center_ports.items():
                    if k1 < k2 and t in dist_map:
                        d[(k1, k2)] = dist_map[t]
            new_dists[name] = d
        dists = new_dists

    return dists["T"][("E", "W")]


def main() -> None:
    assert solve_part1(EXAMPLE_INPUT, expansions=0) == 40
    assert solve_part1(EXAMPLE_INPUT, expansions=8) == 19472200

    input_path = Path("inputs/day12/puzzle_input.txt")
    text = input_path.read_text()
    print(f"Part 1: {solve_part1(text, expansions=8)}")


if __name__ == "__main__":
    main()
