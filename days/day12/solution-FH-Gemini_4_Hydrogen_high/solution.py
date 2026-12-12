from collections import deque
import heapq
from pathlib import Path


def parse_rooms(text: str) -> dict[str, tuple[list[str], list[str]]]:
    blocks = text.split('Room "')
    rooms = {}
    for b in blocks[1:]:
        lines = [l.strip() for l in b.splitlines() if l.strip()]
        name = lines[0][0]
        grid_lines = lines[1:]
        n = len(grid_lines) // 2
        assert len(grid_lines) == 2 * n
        assert all(len(row) == n for row in grid_lines)
        rooms[name] = (grid_lines[:n], grid_lines[n:])
    return rooms


def mundane_port_dists(mun: list[str]) -> dict[tuple[str, str], int]:
    n = len(mun)
    m = n // 2
    # Verify single doorway on each outer wall at the center
    assert [i for i, c in enumerate(mun[0]) if c == "."] == [m]
    assert [i for i, c in enumerate(mun[-1]) if c == "."] == [m]
    assert [i for i, r in enumerate(mun) if r[0] == "."] == [m]
    assert [i for i, r in enumerate(mun) if r[-1] == "."] == [m]

    ports = {"T": (0, m), "B": (n - 1, m), "L": (m, 0), "R": (m, n - 1)}
    dists = {}
    for p1, start in ports.items():
        q = deque([(start, 0)])
        seen = {start: 0}
        while q:
            r, c = q[0][0]
            d = q[0][1]
            q.popleft()
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n and mun[nr][nc] == "." and (nr, nc) not in seen:
                    seen[(nr, nc)] = d + 1
                    q.append(((nr, nc), d + 1))
        for p2, end in ports.items():
            if p1 != p2 and end in seen:
                dists[(p1, p2)] = seen[end]
    return dists


def eval_level_with_boundary_check(
    rooms: dict[str, tuple[list[str], list[str]]],
    child_dists: dict[str, dict[tuple[str, str], int]],
) -> dict[str, dict[tuple[str, str], int]]:
    n = len(next(iter(rooms.values()))[0])
    m = n // 2
    opp = {"T": (-1, 0, "B"), "B": (1, 0, "T"), "L": (0, -1, "R"), "R": (0, 1, "L")}
    side_nodes = {
        "T": [(0, i, "T") for i in range(n)],
        "B": [(n - 1, i, "B") for i in range(n)],
        "L": [(i, 0, "L") for i in range(n)],
        "R": [(i, n - 1, "R") for i in range(n)],
    }

    nxt = {}
    for name, (grid, _) in rooms.items():
        res = {}
        for s1 in ("T", "B", "L", "R"):
            for idx1, start in enumerate(side_nodes[s1]):
                pq = [(0, start)]
                dist = {start: 0}
                while pq:
                    d, (r, c, p) = heapq.heappop(pq)
                    if d > dist[(r, c, p)]:
                        continue
                    cd = child_dists[grid[r][c]]
                    for (cp1, cp2), w in cd.items():
                        if cp1 == p:
                            nd = d + w
                            if nd < dist.get((r, c, cp2), 10**30):
                                dist[(r, c, cp2)] = nd
                                heapq.heappush(pq, (nd, (r, c, cp2)))
                    dr, dc, np = opp[p]
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < n and 0 <= nc < n:
                        nd = d + 1
                        if nd < dist.get((nr, nc, np), 10**30):
                            dist[(nr, nc, np)] = nd
                            heapq.heappush(pq, (nd, (nr, nc, np)))
                for s2 in ("T", "B", "L", "R"):
                    for idx2, end in enumerate(side_nodes[s2]):
                        if end in dist and (s1, idx1) != (s2, idx2):
                            if s1 == s2 or idx1 != m or idx2 != m:
                                raise ValueError(
                                    f"Unexpected non-center/same-side boundary connection in {name}: "
                                    f"({s1},{idx1}) -> ({s2},{idx2})"
                                )
                            res[(s1, s2)] = dist[end]
        nxt[name] = res
    return nxt


def solve_part1(text: str, expansions: int = 8) -> int:
    rooms = parse_rooms(text)
    cur = {name: mundane_port_dists(mun) for name, (_, mun) in rooms.items()}
    for _ in range(expansions + 1):
        cur = eval_level_with_boundary_check(rooms, cur)
    return cur["T"][("L", "R")]


def test_example() -> None:
    ex = """Room "T":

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
    assert solve_part1(ex, expansions=0) == 40
    assert solve_part1(ex, expansions=1) == 222
    assert solve_part1(ex, expansions=2) == 1168
    assert solve_part1(ex, expansions=3) == 6006
    assert solve_part1(ex, expansions=8) == 19472200


if __name__ == "__main__":
    test_example()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day12" / "puzzle_input.txt"
    text = input_path.read_text()
    print("Part 1:", solve_part1(text, expansions=8))
