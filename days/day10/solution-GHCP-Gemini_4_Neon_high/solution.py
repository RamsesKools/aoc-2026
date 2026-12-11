from __future__ import annotations

import heapq
from collections import deque
from itertools import combinations
from math import prod
from pathlib import Path

DIRS = ((-1, 0), (1, 0), (0, -1), (0, 1))
OPP = (1, 0, 3, 2)


def parse_regions(text: str) -> list[list[str]]:
    return [block.strip().splitlines() for block in text.strip().split("\n\n") if block.strip()]


def extract_mazes(
    grid: list[str],
) -> list[tuple[int, int, int, tuple[tuple[int, ...], ...], list[list[list[int]]], tuple[tuple[int, int, int, int], ...]]]:
    h, w = len(grid), len(grid[0])
    seen = set()
    mazes = []

    for r in range(h):
        for c in range(w):
            if grid[r][c] == "#" or (r, c) in seen:
                continue
            comp_robots: list[tuple[int, int]] = []
            comp_shelters: list[tuple[int, int]] = []
            cells: list[tuple[int, int]] = []
            q = deque([(r, c)])
            seen.add((r, c))
            while q:
                cr, cc = q.popleft()
                cells.append((cr, cc))
                ch = grid[cr][cc]
                if ch == "@":
                    comp_robots.append((cr, cc))
                elif ch == "S":
                    comp_shelters.append((cr, cc))
                for dr, dc in DIRS:
                    nr, nc = cr + dr, cc + dc
                    if 0 <= nr < h and 0 <= nc < w and grid[nr][nc] != "#" and (nr, nc) not in seen:
                        seen.add((nr, nc))
                        q.append((nr, nc))

            if not comp_robots and not comp_shelters:
                continue
            assert len(comp_robots) == 1 and len(comp_shelters) == 1, (
                f"Expected isolated 1-to-1 robot/shelter component, got {len(comp_robots)} robots and {len(comp_shelters)} shelters"
            )

            cells.sort()
            idx = {cell: i for i, cell in enumerate(cells)}
            n = len(cells)
            s_idx = idx[comp_robots[0]]
            g_idx = idx[comp_shelters[0]]

            trans = []
            rev: list[list[list[int]]] = [[[] for _ in range(4)] for _ in range(n)]
            undirected_edges = 0
            for i, (cr, cc) in enumerate(cells):
                row_t = []
                for d, (dr, dc) in enumerate(DIRS):
                    nxt = (cr + dr, cc + dc)
                    to = idx[nxt] if nxt in idx else i
                    if to != i:
                        undirected_edges += 1
                    row_t.append(to)
                    rev[to][d].append(i)
                trans.append(tuple(row_t))

            # Every component must be a tree for per-direction path requirements to be an exact lower bound.
            assert undirected_edges // 2 == n - 1, "Expected tree maze component"

            req: list[tuple[int, int, int, int] | None] = [None] * n
            req[g_idx] = (0, 0, 0, 0)
            q_req = deque([g_idx])
            while q_req:
                u = q_req.popleft()
                ru = req[u]
                assert ru is not None
                for d in range(4):
                    v = trans[u][d]
                    if v != u and req[v] is None:
                        rv = list(ru)
                        rv[OPP[d]] += 1
                        req[v] = (rv[0], rv[1], rv[2], rv[3])
                        q_req.append(v)

            req_tuple = tuple(r_val for r_val in req if r_val is not None)
            assert len(req_tuple) == n
            mazes.append((n, s_idx, g_idx, tuple(trans), rev, req_tuple))

    return mazes


def min_instructions_part1(grid: list[str]) -> int:
    mazes = extract_mazes(grid)
    return sum(sum(req[s_idx]) for _, s_idx, _, _, _, req in mazes)


def build_pair_pdb(
    n1: int, g1: int, rev1: list[list[list[int]]], n2: int, g2: int, rev2: list[list[list[int]]]
) -> list[int]:
    dist = [-1] * (n1 * n2)
    goal = g1 * n2 + g2
    dist[goal] = 0
    q = deque([goal])
    while q:
        u = q.popleft()
        du = dist[u] + 1
        u1, u2 = divmod(u, n2)
        for d in range(4):
            r1 = rev1[u1][d]
            if not r1:
                continue
            r2 = rev2[u2][d]
            if not r2:
                continue
            for p1 in r1:
                base = p1 * n2
                for p2 in r2:
                    v = base + p2
                    if dist[v] == -1:
                        dist[v] = du
                        q.append(v)
    return dist


def min_instructions_part2(grid: list[str]) -> int:
    mazes = extract_mazes(grid)
    k = len(mazes)
    start = tuple(m[1] for m in mazes)
    goal = tuple(m[2] for m in mazes)
    trans = [m[3] for m in mazes]
    reqs = [m[5] for m in mazes]

    pair_pdbs: list[tuple[int, int, int, list[int]]] = []
    if k >= 2:
        for i, j in combinations(range(k), 2):
            ni, nj = mazes[i][0], mazes[j][0]
            if ni * nj <= 200_000:
                pdb = build_pair_pdb(ni, mazes[i][2], mazes[i][4], nj, mazes[j][2], mazes[j][4])
                pair_pdbs.append((i, j, nj, pdb))

    def heuristic(state: tuple[int, ...]) -> int:
        m0 = m1 = m2 = m3 = 0
        for i in range(k):
            r0, r1, r2, r3 = reqs[i][state[i]]
            if r0 > m0:
                m0 = r0
            if r1 > m1:
                m1 = r1
            if r2 > m2:
                m2 = r2
            if r3 > m3:
                m3 = r3
        best = m0 + m1 + m2 + m3
        for i, j, nj, pdb in pair_pdbs:
            d = pdb[state[i] * nj + state[j]]
            if d == -1:
                return 10**9
            if d > best:
                best = d
        return best

    pq: list[tuple[int, int, tuple[int, ...]]] = [(heuristic(start), 0, start)]
    g_score: dict[tuple[int, ...], int] = {start: 0}

    while pq:
        _, g, state = heapq.heappop(pq)
        if g != g_score.get(state):
            continue
        if state == goal:
            return g
        ng = g + 1
        for d in range(4):
            nxt = tuple(trans[i][state[i]][d] for i in range(k))
            if nxt == state:
                continue
            prev = g_score.get(nxt)
            if prev is None or ng < prev:
                h_val = heuristic(nxt)
                if h_val < 10**9:
                    g_score[nxt] = ng
                    heapq.heappush(pq, (ng + h_val, ng, nxt))

    raise ValueError("No broadcast instruction sequence found")


def solve_part1(text: str) -> int:
    return prod(min_instructions_part1(region) for region in parse_regions(text))


def solve_part2(text: str) -> int:
    return prod(min_instructions_part2(region) for region in parse_regions(text))


EXAMPLE = """\
###################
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
#########################
"""


def main() -> None:
    example_regions = parse_regions(EXAMPLE)
    example_p1 = [min_instructions_part1(r) for r in example_regions]
    assert example_p1 == [28, 36, 48], f"Unexpected Part 1 example counts: {example_p1}"
    assert prod(example_p1) == 48384

    example_p2 = [min_instructions_part2(r) for r in example_regions]
    assert example_p2 == [21, 16, 34], f"Unexpected Part 2 example counts: {example_p2}"
    assert prod(example_p2) == 21 * 16 * 34

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day10" / "puzzle_input.txt"
    text = input_path.read_text()
    regions = parse_regions(text)

    p1_counts = [min_instructions_part1(r) for r in regions]
    print("Part 1 region counts:", p1_counts)
    print("Part 1:", prod(p1_counts))

    p2_counts = [min_instructions_part2(r) for r in regions]
    print("Part 2 region counts:", p2_counts)
    print("Part 2:", prod(p2_counts))


if __name__ == "__main__":
    main()
