from collections import deque
import heapq
from pathlib import Path


def parse_input(text: str):
    blocks = text.strip().split("\n\n\n")
    rooms = {}
    for b in blocks:
        parts = b.strip().split("\n\n")
        name = parts[0].split('"')[1]
        rec = parts[1].splitlines()
        mun = parts[2].splitlines()
        rooms[name] = (rec, mun)
    return rooms


def bfs_mundane(grid):
    n = len(grid)
    mid = n // 2
    # 0=T, 1=R, 2=B, 3=L
    doors = [(0, mid), (mid, n - 1), (n - 1, mid), (mid, 0)]
    mat = [[None] * 4 for _ in range(4)]
    for i, start in enumerate(doors):
        q = deque([(start[0], start[1], 0)])
        dist = {start: 0}
        while q:
            r, c, d = q.popleft()
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] == "." and (nr, nc) not in dist:
                    dist[(nr, nc)] = d + 1
                    q.append((nr, nc, d + 1))
        for j, target in enumerate(doors):
            if target in dist:
                mat[i][j] = dist[target]
    return mat


def step_level(rooms, prev_dists):
    # Compute next-level 4x4 doorway distance matrices for all rooms
    # Doors: 0=T, 1=R, 2=B, 3=L
    next_dists = {}
    for name, (rec, _mun) in rooms.items():
        n = len(rec)
        mid = n // 2
        center_doors = [
            (0, mid, 0),      # T
            (mid, n - 1, 1),  # R
            (n - 1, mid, 2),  # B
            (mid, 0, 3),      # L
        ]
        mat = [[None] * 4 for _ in range(4)]
        for i, start in enumerate(center_doors):
            dist = {start: 0}
            pq = [(0, start[0], start[1], start[2])]
            while pq:
                d, r, c, s = heapq.heappop(pq)
                if d > dist[(r, c, s)]:
                    continue
                # Move within current subroom (r, c)
                sub_mat = prev_dists[rec[r][c]][s]
                for ns in range(4):
                    w = sub_mat[ns]
                    if w is not None and ns != s:
                        nd = d + w
                        nxt = (r, c, ns)
                        if nd < dist.get(nxt, float("inf")):
                            dist[nxt] = nd
                            heapq.heappush(pq, (nd, r, c, ns))
                # Step across doorway to adjacent subroom
                if s == 0 and r > 0:
                    nxt = (r - 1, c, 2)
                elif s == 1 and c + 1 < n:
                    nxt = (r, c + 1, 3)
                elif s == 2 and r + 1 < n:
                    nxt = (r + 1, c, 0)
                elif s == 3 and c > 0:
                    nxt = (r, c - 1, 1)
                else:
                    nxt = None
                if nxt is not None:
                    nd = d + 1
                    if nd < dist.get(nxt, float("inf")):
                        dist[nxt] = nd
                        heapq.heappush(pq, (nd, nxt[0], nxt[1], nxt[2]))
            for j, target in enumerate(center_doors):
                if target in dist:
                    mat[i][j] = dist[target]
        next_dists[name] = mat
    return next_dists


def solve_part1(text: str, expansions: int = 8) -> int:
    rooms = parse_input(text)
    dists = {name: bfs_mundane(mun) for name, (_rec, mun) in rooms.items()}
    # 0 recursive expansions = 1 level of recursive room T filled with mundane rooms
    for _ in range(expansions + 1):
        dists = step_level(rooms, dists)
    # Left (3) to Right (1) of room T
    return dists["T"][3][1]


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
##.##
"""


def main():
    ex0 = solve_part1(EXAMPLE, expansions=0)
    assert ex0 == 40, f"Expected 40, got {ex0}"
    ex8 = solve_part1(EXAMPLE, expansions=8)
    assert ex8 == 19472200, f"Expected 19472200, got {ex8}"
    print(f"Example tests passed: exp=0 -> {ex0}, exp=8 -> {ex8}")

    input_path = Path("inputs/day12/puzzle_input.txt")
    text = input_path.read_text()
    ans1 = solve_part1(text, expansions=8)
    print(f"Part 1: {ans1}")


if __name__ == "__main__":
    main()
