from collections import deque
import math
from pathlib import Path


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


def min_instructions_part1(block: str) -> int:
    grid = block.strip().splitlines()
    rows = len(grid)
    cols = len(grid[0])
    visited_comp: set[tuple[int, int]] = set()
    total_instructions = 0

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "#" or (r, c) in visited_comp:
                continue

            comp_q = deque([(r, c)])
            visited_comp.add((r, c))
            comp_robots: list[tuple[int, int]] = []
            comp_shelters: set[tuple[int, int]] = set()

            while comp_q:
                cr, cc = comp_q.popleft()
                ch = grid[cr][cc]
                if ch == "@":
                    comp_robots.append((cr, cc))
                elif ch == "S":
                    comp_shelters.add((cr, cc))

                for dr, dc in DIRS:
                    nr, nc = cr + dr, cc + dc
                    if (
                        0 <= nr < rows
                        and 0 <= nc < cols
                        and grid[nr][nc] != "#"
                        and (nr, nc) not in visited_comp
                    ):
                        visited_comp.add((nr, nc))
                        comp_q.append((nr, nc))

            if not comp_robots:
                continue

            if len(comp_robots) == 1:
                sr, sc = comp_robots[0]
                bfs_q = deque([(sr, sc, 0)])
                seen = {(sr, sc)}
                found = None
                while bfs_q:
                    cr, cc, dist = bfs_q.popleft()
                    if (cr, cc) in comp_shelters:
                        found = dist
                        break
                    for dr, dc in DIRS:
                        nr, nc = cr + dr, cc + dc
                        if (
                            0 <= nr < rows
                            and 0 <= nc < cols
                            and grid[nr][nc] != "#"
                            and (nr, nc) not in seen
                        ):
                            seen.add((nr, nc))
                            bfs_q.append((nr, nc, dist + 1))
                if found is None:
                    raise ValueError("Robot cannot reach any shelter")
                total_instructions += found
            else:
                start_state = tuple(sorted(comp_robots))
                bfs_q = deque([(start_state, 0)])
                seen_states = {start_state}
                found = None
                while bfs_q:
                    state, dist = bfs_q.popleft()
                    if all(pos in comp_shelters for pos in state):
                        found = dist
                        break
                    occupied = set(state)
                    for idx, (cr, cc) in enumerate(state):
                        for dr, dc in DIRS:
                            nr, nc = cr + dr, cc + dc
                            if (
                                0 <= nr < rows
                                and 0 <= nc < cols
                                and grid[nr][nc] != "#"
                                and (nr, nc) not in occupied
                            ):
                                nxt = list(state)
                                nxt[idx] = (nr, nc)
                                nxt_state = tuple(sorted(nxt))
                                if nxt_state not in seen_states:
                                    seen_states.add(nxt_state)
                                    bfs_q.append((nxt_state, dist + 1))
                if found is None:
                    raise ValueError("Robots in component cannot all reach shelters")
                total_instructions += found

    return total_instructions


def _parse_broadcast_submazes(
    block: str,
) -> list[tuple[int, int, int, list[list[int]], list[list[list[int]]]]]:
    grid = block.strip().splitlines()
    rows = len(grid)
    cols = len(grid[0])
    visited: set[tuple[int, int]] = set()
    mazes = []

    for c0 in range(cols):
        for r0 in range(rows):
            if grid[r0][c0] == "#" or (r0, c0) in visited:
                continue
            q = deque([(r0, c0)])
            visited.add((r0, c0))
            cells: list[tuple[int, int]] = []
            while q:
                r, c = q.popleft()
                cells.append((r, c))
                for dr, dc in DIRS:
                    nr, nc = r + dr, c + dc
                    if (
                        0 <= nr < rows
                        and 0 <= nc < cols
                        and grid[nr][nc] != "#"
                        and (nr, nc) not in visited
                    ):
                        visited.add((nr, nc))
                        q.append((nr, nc))

            robots = [pos for pos in cells if grid[pos[0]][pos[1]] == "@"]
            shelters = [pos for pos in cells if grid[pos[0]][pos[1]] == "S"]
            if not robots:
                continue
            if len(robots) != 1 or len(shelters) != 1:
                raise ValueError("Expected one robot and one shelter per component")

            idx_map = {pos: i for i, pos in enumerate(cells)}
            n = len(cells)
            trans = [[0] * n for _ in range(4)]
            rev_trans: list[list[list[int]]] = [[[] for _ in range(n)] for _ in range(4)]
            start = idx_map[robots[0]]
            goal = idx_map[shelters[0]]

            for i, (r, c) in enumerate(cells):
                for d, (dr, dc) in enumerate(DIRS):
                    ni = idx_map.get((r + dr, c + dc), i)
                    trans[d][i] = ni
                    rev_trans[d][ni].append(i)

            mazes.append((n, start, goal, trans, rev_trans))

    return mazes


def _choose_pdb_subsets(
    mazes: list[tuple[int, int, int, list[list[int]], list[list[list[int]]]]],
    max_pdb_states: int = 100_000,
) -> list[list[int]]:
    k = len(mazes)
    max_size = max(m[0] for m in mazes)
    m = 1
    while m < k and (max_size ** (m + 1)) <= max_pdb_states:
        m += 1
    if m == k:
        return [list(range(k))]

    subsets: list[list[int]] = []
    step = max(1, m // 2)
    for i in range(0, k - m + 1, step):
        subsets.append(list(range(i, i + m)))
    if subsets[-1][-1] != k - 1:
        subsets.append(list(range(k - m, k)))

    if k >= 2 * m:
        stride = k // m
        for offset in range(stride):
            sub = sorted({(offset + j * stride) % k for j in range(m)})
            if len(sub) == m and sub not in subsets:
                subsets.append(sub)

    return subsets


def _build_pdb(
    mazes: list[tuple[int, int, int, list[list[int]], list[list[list[int]]]]],
    subset: list[int],
) -> tuple[list[int], list[int], list[int]]:
    sub_mazes = [mazes[i] for i in subset]
    m_len = len(subset)
    dims = [m[0] for m in sub_mazes]
    strides = [1] * m_len
    total = 1
    for idx in range(m_len - 1, -1, -1):
        strides[idx] = total
        total *= dims[idx]

    inf = 1_000_000_000
    dist = [inf] * total
    goal_code = sum(sub_mazes[idx][2] * strides[idx] for idx in range(m_len))
    dist[goal_code] = 0
    q = deque([goal_code])
    rev_list = [m[4] for m in sub_mazes]

    while q:
        code = q.popleft()
        d_next = dist[code] + 1
        rem = code
        coords = [0] * m_len
        for idx in range(m_len):
            coords[idx], rem = divmod(rem, strides[idx])

        for mv in range(4):
            preds = [rev_list[idx][mv][coords[idx]] for idx in range(m_len)]
            if not all(preds):
                continue
            codes = [0]
            for idx in range(m_len):
                s = strides[idx]
                codes = [c + p * s for c in codes for p in preds[idx]]
            for nc in codes:
                if dist[nc] == inf:
                    dist[nc] = d_next
                    q.append(nc)

    return subset, strides, dist


def min_instructions_part2(block: str) -> int:
    mazes = _parse_broadcast_submazes(block)
    subsets = _choose_pdb_subsets(mazes)
    pdbs = [_build_pdb(mazes, sub) for sub in subsets]

    k = len(mazes)
    start = tuple(m[1] for m in mazes)
    goal = tuple(m[2] for m in mazes)
    trans = [m[3] for m in mazes]

    def heuristic(state: tuple[int, ...]) -> int:
        best = 0
        for sub, strides, dist in pdbs:
            code = 0
            for idx, m_i in enumerate(sub):
                code += state[m_i] * strides[idx]
            val = dist[code]
            if val > best:
                best = val
        return best

    h0 = heuristic(start)
    buckets: dict[int, list[tuple[int, ...]]] = {h0: [start]}
    g_score: dict[tuple[int, ...], int] = {start: 0}
    min_f = h0
    inf = 1_000_000_000

    while True:
        while not buckets.get(min_f):
            min_f += 1
        state = buckets[min_f].pop()
        g = g_score[state]
        if g + heuristic(state) > min_f:
            continue
        if state == goal:
            return g

        ng = g + 1
        for mv in range(4):
            nxt = tuple(trans[i][mv][state[i]] for i in range(k))
            if ng < g_score.get(nxt, inf):
                g_score[nxt] = ng
                nf = ng + heuristic(nxt)
                buckets.setdefault(nf, []).append(nxt)


def solve_part1(text: str) -> int:
    blocks = [b for b in text.strip().split("\n\n") if b.strip()]
    return math.prod(min_instructions_part1(b) for b in blocks)


def solve_part2(text: str) -> int:
    blocks = [b for b in text.strip().split("\n\n") if b.strip()]
    return math.prod(min_instructions_part2(b) for b in blocks)


def run_tests() -> None:
    blocks = EXAMPLE.strip().split("\n\n")
    p1_regions = [min_instructions_part1(b) for b in blocks]
    assert p1_regions == [28, 36, 48], f"Part 1 regions mismatch: {p1_regions}"
    assert solve_part1(EXAMPLE) == 48384

    p2_regions = [min_instructions_part2(b) for b in blocks]
    assert p2_regions == [21, 16, 34], f"Part 2 regions mismatch: {p2_regions}"
    assert solve_part2(EXAMPLE) == 21 * 16 * 34


def main() -> None:
    run_tests()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day10" / "puzzle_input.txt"
    puzzle_text = input_path.read_text(encoding="utf-8")
    part1_answer = solve_part1(puzzle_text)
    part2_answer = solve_part2(puzzle_text)
    print(f"Part 1: {part1_answer}")
    print(f"Part 2: {part2_answer}")


if __name__ == "__main__":
    main()
