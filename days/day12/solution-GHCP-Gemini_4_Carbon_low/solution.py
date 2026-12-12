from collections import deque
import heapq
from pathlib import Path
import re


EXAMPLE = """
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


def parse_schematic(text: str) -> dict[str, tuple[list[str], list[str]]]:
    rooms = {}
    for block in re.split(r'(?=Room ")', text.strip()):
        if not block.strip():
            continue
        lines = [line.strip() for line in block.strip().splitlines() if line.strip()]
        name = lines[0].split('"')[1]
        n = len(lines[1])
        rec = lines[1 : 1 + n]
        mun = lines[1 + n : 1 + 2 * n]
        rooms[name] = (rec, mun)
    return rooms


def mundane_door_graph(mun: list[str]) -> dict[str, dict[str, int]]:
    n = len(mun)
    mid = n // 2
    doors = {
        "U": (0, mid),
        "D": (n - 1, mid),
        "L": (mid, 0),
        "R": (mid, n - 1),
    }
    for side, (r, c) in doors.items():
        assert mun[r][c] == ".", f"Expected doorway at {side} ({r}, {c})"

    adj: dict[str, dict[str, int]] = {d: {} for d in doors}
    for d1, p1 in doors.items():
        q = deque([(p1[0], p1[1], 0)])
        seen = {p1}
        while q:
            r, c, dist = q.popleft()
            for d2, p2 in doors.items():
                if (r, c) == p2 and d1 != d2:
                    adj[d1][d2] = dist
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n and mun[nr][nc] == "." and (nr, nc) not in seen:
                    seen.add((nr, nc))
                    q.append((nr, nc, dist + 1))
    return adj


def expand_level(
    rooms: dict[str, tuple[list[str], list[str]]],
    sub_adj: dict[str, dict[str, dict[str, int]]],
) -> dict[str, dict[str, dict[str, int]]]:
    n = len(next(iter(rooms.values()))[0])
    mid = n // 2
    step_map = {
        "U": (-1, 0, "D"),
        "D": (1, 0, "U"),
        "L": (0, -1, "R"),
        "R": (0, 1, "L"),
    }

    bdoors = []
    for i in range(n):
        bdoors.extend([("U", 0, i, "U"), ("D", n - 1, i, "D"), ("L", i, 0, "L"), ("R", i, n - 1, "R")])

    next_adj: dict[str, dict[str, dict[str, int]]] = {}
    for name, (rec, _) in rooms.items():
        adj: dict[str, dict[str, int]] = {d: {} for d in "UDLR"}
        for ls1, sr, sc, sd in bdoors:
            pq = [(0, sr, sc, sd)]
            dist = {(sr, sc, sd): 0}
            while pq:
                d, r, c, door = heapq.heappop(pq)
                if d > dist[(r, c, door)]:
                    continue
                for ndoor, w in sub_adj[rec[r][c]][door].items():
                    nd = d + w
                    state = (r, c, ndoor)
                    if nd < dist.get(state, 10**30):
                        dist[state] = nd
                        heapq.heappush(pq, (nd, r, c, ndoor))
                dr, dc, op = step_map[door]
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n:
                    nd = d + 1
                    state = (nr, nc, op)
                    if nd < dist.get(state, 10**30):
                        dist[state] = nd
                        heapq.heappush(pq, (nd, nr, nc, op))

            idx1 = sr if ls1 in "LR" else sc
            for ls2, tr, tc, td in bdoors:
                if (ls2, tr, tc, td) != (ls1, sr, sc, sd) and (tr, tc, td) in dist:
                    idx2 = tr if ls2 in "LR" else tc
                    assert idx1 == mid and idx2 == mid, "Unexpected non-center macro doorway"
                    if ls1 != ls2:
                        adj[ls1][ls2] = dist[(tr, tc, td)]
        next_adj[name] = adj
    return next_adj


def solve_part1(text: str, expansions: int = 8) -> int:
    rooms = parse_schematic(text)
    cur_adj = {name: mundane_door_graph(mun) for name, (_, mun) in rooms.items()}
    for _ in range(expansions + 1):
        cur_adj = expand_level(rooms, cur_adj)
    return cur_adj["T"]["L"]["R"]


def main() -> None:
    assert solve_part1(EXAMPLE, expansions=0) == 40
    assert solve_part1(EXAMPLE, expansions=8) == 19472200

    puzzle_path = Path(__file__).resolve().parents[3] / "inputs" / "day12" / "puzzle_input.txt"
    text = puzzle_path.read_text()
    ans1 = solve_part1(text, expansions=8)
    print(f"Part 1: {ans1}")


if __name__ == "__main__":
    main()
