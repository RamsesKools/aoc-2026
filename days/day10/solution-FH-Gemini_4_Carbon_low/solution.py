from collections import deque
from pathlib import Path
import heapq
import math


EXAMPLE = """###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################"""

DIRS = ((-1, 0), (1, 0), (0, -1), (0, 1))
DIR_NAMES = ("U", "D", "L", "R")


def solve_component_part1(
    open_cells: set[tuple[int, int]],
    robots: list[tuple[int, int]],
    shelters: set[tuple[int, int]],
) -> int:
    if not robots:
        return 0
    if len(robots) == 1:
        start = robots[0]
        q = deque([(start, 0)])
        vis = {start}
        while q:
            (y, x), d = q.popleft()
            if (y, x) in shelters:
                return d
            for dy, dx in DIRS:
                nxt = (y + dy, x + dx)
                if nxt in open_cells and nxt not in vis:
                    vis.add(nxt)
                    q.append((nxt, d + 1))
        raise ValueError("Unreachable shelter")

    init_state = tuple(sorted(robots))
    q = deque([(init_state, 0)])
    vis = {init_state}
    while q:
        state, d = q.popleft()
        if all(pos in shelters for pos in state):
            return d
        occupied = set(state)
        for i, (y, x) in enumerate(state):
            for dy, dx in DIRS:
                nxt = (y + dy, x + dx)
                if nxt in open_cells and nxt not in occupied:
                    new_state = tuple(sorted(state[:i] + (nxt,) + state[i + 1 :]))
                    if new_state not in vis:
                        vis.add(new_state)
                        q.append((new_state, d + 1))
    raise ValueError("Unreachable shelter configuration")


def min_instructions_part1(region_text: str) -> int:
    lines = region_text.splitlines()
    open_cells: set[tuple[int, int]] = set()
    robots: set[tuple[int, int]] = set()
    shelters: set[tuple[int, int]] = set()

    for y, row in enumerate(lines):
        for x, ch in enumerate(row):
            if ch != "#":
                open_cells.add((y, x))
            if ch == "@":
                robots.add((y, x))
            elif ch == "S":
                shelters.add((y, x))

    visited: set[tuple[int, int]] = set()
    total_instructions = 0

    for cell in open_cells:
        if cell in visited:
            continue
        comp_cells: set[tuple[int, int]] = {cell}
        q = deque([cell])
        visited.add(cell)
        while q:
            y, x = q.popleft()
            for dy, dx in DIRS:
                nxt = (y + dy, x + dx)
                if nxt in open_cells and nxt not in visited:
                    visited.add(nxt)
                    comp_cells.add(nxt)
                    q.append(nxt)

        comp_robots = [p for p in comp_cells if p in robots]
        comp_shelters = {p for p in comp_cells if p in shelters}
        total_instructions += solve_component_part1(comp_cells, comp_robots, comp_shelters)

    return total_instructions


def build_robot_components(region_text: str):
    lines = region_text.splitlines()
    open_cells = {
        (y, x)
        for y, row in enumerate(lines)
        for x, ch in enumerate(row)
        if ch != "#"
    }
    robots = sorted(
        (y, x)
        for y, row in enumerate(lines)
        for x, ch in enumerate(row)
        if ch == "@"
    )
    shelters = {
        (y, x)
        for y, row in enumerate(lines)
        for x, ch in enumerate(row)
        if ch == "S"
    }

    comps = []
    seen_cells: set[tuple[int, int]] = set()
    for ry, rx in robots:
        q = deque([(ry, rx)])
        vis = {(ry, rx)}
        while q:
            y, x = q.popleft()
            for dy, dx in DIRS:
                nxt = (y + dy, x + dx)
                if nxt in open_cells and nxt not in vis:
                    vis.add(nxt)
                    q.append(nxt)
        if vis & seen_cells:
            raise ValueError("Multiple robots in same connected component not supported in PDB fast path")
        seen_cells |= vis

        nodes = sorted(vis)
        idx_map = {p: i for i, p in enumerate(nodes)}
        n = len(nodes)
        start_idx = idx_map[(ry, rx)]
        goal_indices = [idx_map[p] for p in nodes if p in shelters]
        if len(goal_indices) != 1:
            raise ValueError("Expected exactly one shelter per isolated robot component")
        goal_idx = goal_indices[0]

        trans = [
            [idx_map.get((y + dy, x + dx), idx_map[(y, x)]) for y, x in nodes]
            for dy, dx in DIRS
        ]
        rev = [[[] for _ in range(n)] for _ in range(4)]
        for u in range(n):
            for d in range(4):
                rev[d][trans[d][u]].append(u)

        INF = 10**9
        dist1 = [INF] * n
        dist1[goal_idx] = 0
        dq = deque([goal_idx])
        while dq:
            v = dq.popleft()
            nd = dist1[v] + 1
            for d in range(4):
                for u in rev[d][v]:
                    if dist1[u] > nd:
                        dist1[u] = nd
                        dq.append(u)

        comps.append((n, start_idx, goal_idx, trans, rev, dist1))
    return comps


def build_pdb(comps, indices: list[int]):
    m = len(indices)
    dims = [comps[i][0] for i in indices]
    total = 1
    strides = [1] * m
    for a in range(m - 1, -1, -1):
        strides[a] = total
        total *= dims[a]

    revs = [comps[i][4] for i in indices]
    goal_code = sum(comps[indices[a]][2] * strides[a] for a in range(m))
    INF = 10**9
    dist = [INF] * total
    dist[goal_code] = 0
    dq = deque([goal_code])

    while dq:
        code = dq.popleft()
        nd = dist[code] + 1
        rem = code
        coords = [0] * m
        for a in range(m):
            coords[a] = rem // strides[a]
            rem %= strides[a]

        for d in range(4):
            lists = [revs[a][d][coords[a]] for a in range(m)]
            if any(not lst for lst in lists):
                continue
            cur = [0]
            for a in range(m):
                st = strides[a]
                cur = [c + u * st for c in cur for u in lists[a]]
            for pcode in cur:
                if dist[pcode] > nd:
                    dist[pcode] = nd
                    dq.append(pcode)

    return indices, strides, dist


def verify_broadcast_sequence(region_text: str, seq: str) -> None:
    lines = region_text.splitlines()
    open_cells = {
        (y, x)
        for y, row in enumerate(lines)
        for x, ch in enumerate(row)
        if ch != "#"
    }
    positions = sorted(
        (y, x)
        for y, row in enumerate(lines)
        for x, ch in enumerate(row)
        if ch == "@"
    )
    shelters = {
        (y, x)
        for y, row in enumerate(lines)
        for x, ch in enumerate(row)
        if ch == "S"
    }
    move_map = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
    for ch in seq:
        dy, dx = move_map[ch]
        # Disjoint components guarantee no inter-robot collisions, check anyway
        next_pos = []
        for y, x in positions:
            cand = (y + dy, x + dx)
            next_pos.append(cand if cand in open_cells else (y, x))
        assert len(set(next_pos)) == len(positions), "Robot collision!"
        positions = next_pos
    assert all(p in shelters for p in positions), "Not all robots in shelters!"


def min_instructions_part2(region_text: str) -> int:
    comps = build_robot_components(region_text)
    k = len(comps)
    max_n = max(c[0] for c in comps)

    pdbs = []
    if max_n <= 40:
        # Group into chunks whose product <= 100_000 for strong pattern databases
        chunk: list[int] = []
        prod = 1
        for i in range(k):
            if chunk and prod * comps[i][0] > 100_000:
                if len(chunk) >= 2:
                    pdbs.append(build_pdb(comps, chunk))
                chunk = [i]
                prod = comps[i][0]
            else:
                chunk.append(i)
                prod *= comps[i][0]
        if len(chunk) >= 2:
            pdbs.append(build_pdb(comps, chunk))

        # Also add strided cross-chunks if k > 4
        if k > 4:
            step = max(2, (k + 2) // 3)
            for offset in range(step):
                sub = list(range(offset, k, step))
                sub_prod = math.prod(comps[i][0] for i in sub)
                if len(sub) >= 2 and sub_prod <= 100_000:
                    pdbs.append(build_pdb(comps, sub))
    elif max_n <= 200 and k <= 6:
        for i in range(k):
            for j in range(i + 1, k):
                pdbs.append(build_pdb(comps, [i, j]))

    dist1_list = [c[5] for c in comps]
    trans_by_dir = [[comps[i][3][d] for i in range(k)] for d in range(4)]

    def heuristic(state: tuple[int, ...]) -> int:
        best = max(dist1_list[i][state[i]] for i in range(k))
        for indices, strides, dist in pdbs:
            code = 0
            for a, idx in enumerate(indices):
                code += state[idx] * strides[a]
            v = dist[code]
            if v > best:
                best = v
        return best

    start = tuple(c[1] for c in comps)
    goal = tuple(c[2] for c in comps)

    g_score = {start: 0}
    parent: dict[tuple[int, ...], tuple[tuple[int, ...], str]] = {}
    pq = [(heuristic(start), 0, start)]

    while pq:
        f, g, u = heapq.heappop(pq)
        if u == goal:
            # Reconstruct and verify path
            moves = []
            cur = u
            while cur != start:
                prev, dch = parent[cur]
                moves.append(dch)
                cur = prev
            seq = "".join(reversed(moves))
            assert len(seq) == g
            verify_broadcast_sequence(region_text, seq)
            return g
        if g > g_score[u]:
            continue
        ng = g + 1
        for d in range(4):
            td = trans_by_dir[d]
            v = tuple(td[i][u[i]] for i in range(k))
            if v != u and ng < g_score.get(v, 10**9):
                g_score[v] = ng
                parent[v] = (u, DIR_NAMES[d])
                heapq.heappush(pq, (ng + heuristic(v), ng, v))

    raise ValueError("Unreachable broadcast shelter state")


def solve_part1(text: str) -> int:
    regions = [r for r in text.strip().split("\n\n") if r.strip()]
    return math.prod(min_instructions_part1(r) for r in regions)


def solve_part2(text: str) -> int:
    regions = [r for r in text.strip().split("\n\n") if r.strip()]
    return math.prod(min_instructions_part2(r) for r in regions)


def main() -> None:
    assert solve_part1(EXAMPLE) == 48384
    assert solve_part2(EXAMPLE) == 21 * 16 * 34

    puzzle_path = Path("inputs/day10/puzzle_input.txt")
    puzzle_text = puzzle_path.read_text()

    ans1 = solve_part1(puzzle_text)
    print(f"Part 1: {ans1}")

    ans2 = solve_part2(puzzle_text)
    print(f"Part 2: {ans2}")


if __name__ == "__main__":
    main()
