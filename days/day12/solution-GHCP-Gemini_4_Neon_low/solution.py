from collections import deque
import heapq
from pathlib import Path

OPP = {
    "N": (-1, 0, "S"),
    "S": (1, 0, "N"),
    "W": (0, -1, "E"),
    "E": (0, 1, "W"),
}


def parse_input(text: str) -> dict[str, tuple[list[str], list[str]]]:
    rooms = {}
    for block in text.strip().split("\n\n\n"):
        parts = block.strip().split("\n\n")
        name = parts[0].split('"')[1]
        rec = parts[1].splitlines()
        mun = parts[2].splitlines()
        rooms[name] = (rec, mun)
    return rooms


def mundane_distances(grid: list[str]) -> dict[tuple[str, str], int]:
    size = len(grid)
    doors = {}
    for i in range(size):
        if grid[0][i] == ".":
            doors["N"] = (0, i)
        if grid[size - 1][i] == ".":
            doors["S"] = (size - 1, i)
        if grid[i][0] == ".":
            doors["W"] = (i, 0)
        if grid[i][size - 1] == ".":
            doors["E"] = (i, size - 1)

    dists = {}
    for d1, start in doors.items():
        q = deque([(start[0], start[1], 0)])
        vis = {start}
        while q:
            r, c, d = q.popleft()
            for d2, pos in doors.items():
                if (r, c) == pos:
                    dists[(d1, d2)] = d
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < size and 0 <= nc < size and grid[nr][nc] == "." and (nr, nc) not in vis:
                    vis.add((nr, nc))
                    q.append((nr, nc, d + 1))
    return dists


def expand_level(
    dp: dict[str, dict[tuple[str, str], int]],
    rooms: dict[str, tuple[list[str], list[str]]],
) -> dict[str, dict[tuple[str, str], int]]:
    new_dp = {}
    for name, (rec, _) in rooms.items():
        size = len(rec)
        mid = size // 2
        centers = {
            "N": (0, mid, "N"),
            "S": (size - 1, mid, "S"),
            "W": (mid, 0, "W"),
            "E": (mid, size - 1, "E"),
        }
        dists = {}
        for side1, start in centers.items():
            best = {start: 0}
            pq = [(0, start)]
            while pq:
                d, (r, c, s) = heapq.heappop(pq)
                if d > best[(r, c, s)]:
                    continue
                rname = rec[r][c]
                room_d = dp[rname]
                for s2 in "NSWE":
                    if (s, s2) in room_d:
                        nd = d + room_d[(s, s2)]
                        nxt = (r, c, s2)
                        if nd < best.get(nxt, 10**30):
                            best[nxt] = nd
                            heapq.heappush(pq, (nd, nxt))
                dr, dc, ns = OPP[s]
                nr, nc = r + dr, c + dc
                if 0 <= nr < size and 0 <= nc < size:
                    nd = d + 1
                    nxt = (nr, nc, ns)
                    if nd < best.get(nxt, 10**30):
                        best[nxt] = nd
                        heapq.heappush(pq, (nd, nxt))
            for side2, end in centers.items():
                if end in best:
                    dists[(side1, side2)] = best[end]
        new_dp[name] = dists
    return new_dp


def solve_part1(text: str, expansions: int = 8) -> int:
    rooms = parse_input(text)
    dp = {name: mundane_distances(mun) for name, (_, mun) in rooms.items()}
    # 1 initial recursive deployment of T + `expansions` recursive expansions
    for _ in range(expansions + 1):
        dp = expand_level(dp, rooms)
    return dp["T"][("W", "E")]


EXAMPLE = """Room "T":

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
##.##"""


def main() -> None:
    assert solve_part1(EXAMPLE, expansions=0) == 40
    assert solve_part1(EXAMPLE, expansions=8) == 19472200

    input_path = Path("inputs/day12/puzzle_input.txt")
    text = input_path.read_text()
    print("Part 1:", solve_part1(text, expansions=8))


if __name__ == "__main__":
    main()
