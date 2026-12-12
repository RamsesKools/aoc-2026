from collections import deque
import heapq
from pathlib import Path


def parse_input(text: str) -> dict[str, tuple[list[str], list[str]]]:
    blocks = [b.strip() for b in text.split('Room "') if b.strip()]
    rooms: dict[str, tuple[list[str], list[str]]] = {}
    for block in blocks:
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        name = lines[0][0]
        split_idx = next(
            i for i, line in enumerate(lines[1:], 1) if set(line) <= {"#", "."}
        )
        rec_grid = lines[1:split_idx]
        mun_grid = lines[split_idx:]
        rooms[name] = (rec_grid, mun_grid)
    return rooms


def compute_mundane_distances(mun_grid: list[str]) -> dict[tuple[str, str], int]:
    h, w = len(mun_grid), len(mun_grid[0])
    assert h == w and h % 2 == 1
    m = h // 2

    # Verify each outer wall has exactly one opening at the center.
    assert [c for c in range(w) if mun_grid[0][c] == "."] == [m]
    assert [c for c in range(w) if mun_grid[h - 1][c] == "."] == [m]
    assert [r for r in range(h) if mun_grid[r][0] == "."] == [m]
    assert [r for r in range(h) if mun_grid[r][w - 1] == "."] == [m]

    doors = {"N": (0, m), "S": (h - 1, m), "W": (m, 0), "E": (m, w - 1)}
    edges: dict[tuple[str, str], int] = {}
    for d1, start in doors.items():
        dist = {start: 0}
        q = deque([start])
        while q:
            r, c = q.popleft()
            d = dist[(r, c)]
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < h and 0 <= nc < w and mun_grid[nr][nc] == "." and (nr, nc) not in dist:
                    dist[(nr, nc)] = d + 1
                    q.append((nr, nc))
        for d2, target in doors.items():
            if d1 != d2 and target in dist:
                edges[(d1, d2)] = dist[target]
    return edges


def step_recursive_level(
    rooms: dict[str, tuple[list[str], list[str]]],
    sub_edges: dict[str, dict[tuple[str, str], int]],
    verify_invariant: bool = True,
) -> dict[str, dict[tuple[str, str], int]]:
    next_edges: dict[str, dict[tuple[str, str], int]] = {}
    for name, (rec_grid, _) in rooms.items():
        size = len(rec_grid)
        mid = size // 2
        adj: dict[tuple[int, int, str], list[tuple[tuple[int, int, str], int]]] = {}

        def add_edge(u: tuple[int, int, str], v: tuple[int, int, str], w: int) -> None:
            adj.setdefault(u, []).append((v, w))
            adj.setdefault(v, []).append((u, w))

        for r in range(size):
            for c in range(size):
                room_type = rec_grid[r][c]
                for (d1, d2), weight in sub_edges[room_type].items():
                    if d1 < d2:
                        add_edge((r, c, d1), (r, c, d2), weight)
                if r + 1 < size:
                    add_edge((r, c, "S"), (r + 1, c, "N"), 1)
                if c + 1 < size:
                    add_edge((r, c, "E"), (r, c + 1, "W"), 1)

        if verify_invariant:
            outer_ports: set[tuple[int, int, str]] = set()
            for i in range(size):
                outer_ports.add((0, i, "N"))
                outer_ports.add((size - 1, i, "S"))
                outer_ports.add((i, 0, "W"))
                outer_ports.add((i, size - 1, "E"))

            center_set = {
                (0, mid, "N"),
                (size - 1, mid, "S"),
                (mid, 0, "W"),
                (mid, size - 1, "E"),
            }
            for port in outer_ports - center_set:
                vis = {port}
                q = deque([port])
                while q:
                    u = q.popleft()
                    for v, _ in adj.get(u, ()):
                        if v not in vis:
                            vis.add(v)
                            q.append(v)
                assert not (vis & (outer_ports - {port})), (
                    f"Room {name}: non-center outer port {port} reaches another outer port"
                )

        center_nodes = {
            "N": (0, mid, "N"),
            "S": (size - 1, mid, "S"),
            "W": (mid, 0, "W"),
            "E": (mid, size - 1, "E"),
        }
        edges: dict[tuple[str, str], int] = {}
        for d1, start in center_nodes.items():
            dist = {start: 0}
            pq: list[tuple[int, tuple[int, int, str]]] = [(0, start)]
            while pq:
                d, u = heapq.heappop(pq)
                if d > dist[u]:
                    continue
                for v, w in adj.get(u, ()):
                    nd = d + w
                    if nd < dist.get(v, 10**60):
                        dist[v] = nd
                        heapq.heappush(pq, (nd, v))
            for d2, target in center_nodes.items():
                if d1 != d2 and target in dist:
                    edges[(d1, d2)] = dist[target]
        next_edges[name] = edges
    return next_edges


def solve_part1(text: str, expansions: int = 8) -> int:
    rooms = parse_input(text)
    edges = {name: compute_mundane_distances(mun) for name, (_, mun) in rooms.items()}
    # 0 expansions = 1 recursive level (Room T deployed recursively once, then mundane)
    for _ in range(expansions + 1):
        edges = step_recursive_level(rooms, edges, verify_invariant=True)
    return edges["T"][("W", "E")]


EXAMPLE = '''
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
'''


def main() -> None:
    assert solve_part1(EXAMPLE, expansions=0) == 40
    assert solve_part1(EXAMPLE, expansions=1) == 222
    assert solve_part1(EXAMPLE, expansions=8) == 19472200

    input_path = Path("inputs/day12/puzzle_input.txt")
    puzzle_text = input_path.read_text()

    part1_answer = solve_part1(puzzle_text, expansions=8)
    print(f"Part 1: {part1_answer}")


if __name__ == "__main__":
    main()
