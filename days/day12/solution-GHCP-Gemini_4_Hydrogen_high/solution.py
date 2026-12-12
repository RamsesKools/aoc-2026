from collections import deque
import heapq
from pathlib import Path


def parse_rooms(text: str) -> dict[str, tuple[list[str], list[str]]]:
    rooms: dict[str, tuple[list[str], list[str]]] = {}
    for block in text.strip().split("Room ")[1:]:
        lines = [line.strip() for line in block.strip().splitlines() if line.strip()]
        name = lines[0][1]
        n = len(lines[1])
        rec = lines[1 : 1 + n]
        mun = lines[1 + n : 1 + 2 * n]
        assert len(rec) == n and len(mun) == n
        rooms[name] = (rec, mun)
    return rooms


def bfs_grid(grid: list[str], start: tuple[int, int]) -> dict[tuple[int, int], int]:
    n = len(grid)
    q = deque([(start, 0)])
    dist = {start: 0}
    while q:
        (r, c), d = q.popleft()
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < n and grid[nr][nc] == "." and (nr, nc) not in dist:
                dist[(nr, nc)] = d + 1
                q.append(((nr, nc), d + 1))
    return dist


def compute_level0(rooms: dict[str, tuple[list[str], list[str]]]) -> dict[str, dict[tuple[str, str], int]]:
    lvl0: dict[str, dict[tuple[str, str], int]] = {}
    for name, (_, mun) in rooms.items():
        n = len(mun)
        mid = n // 2
        doors = {"T": (0, mid), "B": (n - 1, mid), "L": (mid, 0), "R": (mid, n - 1)}
        # Verify single opening on each outer wall at mid
        assert [c for c in range(n) if mun[0][c] == "."] == [mid]
        assert [c for c in range(n) if mun[n - 1][c] == "."] == [mid]
        assert [r for r in range(n) if mun[r][0] == "."] == [mid]
        assert [r for r in range(n) if mun[r][n - 1] == "."] == [mid]

        dmap: dict[tuple[str, str], int] = {}
        for s in "TBLR":
            ds = bfs_grid(mun, doors[s])
            for t in "TBLR":
                if s != t and doors[t] in ds:
                    dmap[(s, t)] = ds[doors[t]]
        lvl0[name] = dmap
    return lvl0


def verify_center_only_level1(
    rooms: dict[str, tuple[list[str], list[str]]],
    lvl0: dict[str, dict[tuple[str, str], int]],
) -> None:
    """Verify only center ports connect externally at level 1 (soundness of center-port reduction)."""
    for name, (rec, _) in rooms.items():
        n = len(rec)
        mid = n // 2
        adj: dict[tuple[int, int, str], list[tuple[tuple[int, int, str], int]]] = {}
        for r in range(n):
            for c in range(n):
                sub = rec[r][c]
                for (s, t), w in lvl0[sub].items():
                    adj.setdefault((r, c, s), []).append(((r, c, t), w))
                if c + 1 < n:
                    adj.setdefault((r, c, "R"), []).append(((r, c + 1, "L"), 1))
                    adj.setdefault((r, c + 1, "L"), []).append(((r, c, "R"), 1))
                if r + 1 < n:
                    adj.setdefault((r, c, "B"), []).append(((r + 1, c, "T"), 1))
                    adj.setdefault((r + 1, c, "T"), []).append(((r, c, "B"), 1))
        ext = {}
        for i in range(n):
            ext[(0, i, "T")] = ("T", i)
            ext[(n - 1, i, "B")] = ("B", i)
            ext[(i, 0, "L")] = ("L", i)
            ext[(i, n - 1, "R")] = ("R", i)

        for start, (s1, i1) in ext.items():
            dist = {start: 0}
            pq = [(0, start)]
            while pq:
                d, u = heapq.heappop(pq)
                if d > dist[u]:
                    continue
                for v, w in adj.get(u, []):
                    nd = d + w
                    if nd < dist.get(v, 10**18):
                        dist[v] = nd
                        heapq.heappush(pq, (nd, v))
            for node, (s2, i2) in ext.items():
                if node != start and node in dist:
                    assert i1 == mid and i2 == mid, (
                        f"Non-center port active in {name}: {(s1, i1)} -> {(s2, i2)}"
                    )


def solve_part1(text: str, expansions: int = 8) -> int:
    rooms = parse_rooms(text)
    cur = compute_level0(rooms)
    verify_center_only_level1(rooms, cur)

    for _ in range(1, expansions + 2):
        nxt: dict[str, dict[tuple[str, str], int]] = {}
        for name, (rec, _) in rooms.items():
            n = len(rec)
            mid = n // 2
            adj: dict[tuple[int, int, str], list[tuple[tuple[int, int, str], int]]] = {}
            for r in range(n):
                for c in range(n):
                    sub = rec[r][c]
                    for (s, t), w in cur[sub].items():
                        adj.setdefault((r, c, s), []).append(((r, c, t), w))
                    if c + 1 < n:
                        adj.setdefault((r, c, "R"), []).append(((r, c + 1, "L"), 1))
                        adj.setdefault((r, c + 1, "L"), []).append(((r, c, "R"), 1))
                    if r + 1 < n:
                        adj.setdefault((r, c, "B"), []).append(((r + 1, c, "T"), 1))
                        adj.setdefault((r + 1, c, "T"), []).append(((r, c, "B"), 1))

            ext = {
                (0, mid, "T"): "T",
                (n - 1, mid, "B"): "B",
                (mid, 0, "L"): "L",
                (mid, n - 1, "R"): "R",
            }
            dmap: dict[tuple[str, str], int] = {}
            for start, s1 in ext.items():
                dist = {start: 0}
                pq = [(0, start)]
                while pq:
                    d, u = heapq.heappop(pq)
                    if d > dist[u]:
                        continue
                    for v, w in adj.get(u, []):
                        nd = d + w
                        if nd < dist.get(v, 10**18):
                            dist[v] = nd
                            heapq.heappush(pq, (nd, v))
                for node, s2 in ext.items():
                    if node != start and node in dist:
                        dmap[(s1, s2)] = dist[node]
            nxt[name] = dmap
        cur = nxt

    return cur["T"][("L", "R")]


def test_examples() -> None:
    example = """Room "T":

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

    assert solve_part1(example, expansions=0) == 40
    assert solve_part1(example, expansions=8) == 19472200


def main() -> None:
    test_examples()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day12" / "puzzle_input.txt"
    text = input_path.read_text()
    print(f"Part 1: {solve_part1(text, expansions=8)}")


if __name__ == "__main__":
    main()
