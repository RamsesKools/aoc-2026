from collections import deque
import heapq
from math import prod
from pathlib import Path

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

DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
DIR_CHARS = "UDLR"
CHAR_TO_DIR = {ch: d for d, ch in zip(DIRS, DIR_CHARS)}
OPP = [1, 0, 3, 2]


def parse_regions(text: str) -> list[list[str]]:
    regions = []
    for block in text.strip().split("\n\n"):
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if lines:
            regions.append(lines)
    return regions


def extract_components(grid: list[str]):
    height = len(grid)
    width = len(grid[0])
    robots = []
    shelters = set()

    for r, row in enumerate(grid):
        assert len(row) == width
        for c, ch in enumerate(row):
            assert ch in ".#@S", f"Unexpected character {ch!r}"
            if ch == "@":
                robots.append((r, c))
            elif ch == "S":
                shelters.add((r, c))

    assert len(robots) == len(shelters)

    comps = []
    seen_nodes = set()
    seen_shelters = set()

    for start in robots:
        assert start not in seen_nodes, "Two robots in the same connected component"
        nodes = [start]
        seen = {start}
        q = deque([start])
        comp_shelters = []
        while q:
            r, c = q.popleft()
            if grid[r][c] == "S":
                comp_shelters.append((r, c))
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < height and 0 <= nc < width and grid[nr][nc] != "#":
                    if (nr, nc) not in seen:
                        seen.add((nr, nc))
                        nodes.append((nr, nc))
                        q.append((nr, nc))

        assert len(comp_shelters) == 1, f"Expected 1 shelter, found {len(comp_shelters)}"
        shelter = comp_shelters[0]
        seen_nodes.update(seen)
        seen_shelters.add(shelter)

        idx = {pos: i for i, pos in enumerate(nodes)}
        n = len(nodes)
        trans = [[0] * n for _ in range(4)]
        edge_count = 0
        for i, (r, c) in enumerate(nodes):
            for d, (dr, dc) in enumerate(DIRS):
                nxt = (r + dr, c + dc)
                if nxt in idx:
                    trans[d][i] = idx[nxt]
                    edge_count += 1
                else:
                    trans[d][i] = i

        is_tree = (edge_count // 2 == n - 1)
        goal = idx[shelter]

        # Shortest distance to goal from every node
        dist = [-1] * n
        dist[goal] = 0
        dq = deque([goal])
        need = [[0] * n for _ in range(4)]
        while dq:
            u = dq.popleft()
            for d in range(4):
                v = trans[d][u]
                if dist[v] == -1:
                    dist[v] = dist[u] + 1
                    if is_tree:
                        for k in range(4):
                            need[k][v] = need[k][u]
                        need[OPP[d]][v] += 1
                    dq.append(v)

        comps.append(
            {
                "n": n,
                "start": 0,
                "goal": goal,
                "trans": trans,
                "dist": dist,
                "need": need if is_tree else None,
                "is_tree": is_tree,
            }
        )

    assert len(seen_shelters) == len(shelters)
    return comps


def simulate_broadcast(grid: list[str], instructions: str) -> bool:
    height = len(grid)
    width = len(grid[0])
    robots = []
    shelters = set()
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == "@":
                robots.append((r, c))
            elif ch == "S":
                shelters.add((r, c))

    for ch in instructions:
        dr, dc = CHAR_TO_DIR[ch]
        new_robots = []
        for r, c in robots:
            nr, nc = r + dr, c + dc
            if 0 <= nr < height and 0 <= nc < width and grid[nr][nc] != "#":
                new_robots.append((nr, nc))
            else:
                new_robots.append((r, c))
        assert len(set(new_robots)) == len(new_robots), "Robot collision detected"
        robots = new_robots

    return set(robots) == shelters


def min_instructions_region_part1(grid: list[str]) -> int:
    comps = extract_components(grid)
    return sum(c["dist"][c["start"]] for c in comps)


def min_instructions_region_part2(grid: list[str]) -> tuple[int, str]:
    comps = extract_components(grid)
    k = len(comps)
    start = tuple(c["start"] for c in comps)
    goal = tuple(c["goal"] for c in comps)
    trans = [c["trans"] for c in comps]
    dists = [c["dist"] for c in comps]
    all_trees = all(c["is_tree"] for c in comps)
    needs = [c["need"] for c in comps] if all_trees else None

    # Pairwise exact distances are cheap and very strong when components are small and k > 4
    pairs = []
    if k > 4 and max(c["n"] for c in comps) <= 64:
        for i in range(k):
            ni = comps[i]["n"]
            gi = comps[i]["goal"]
            ti = trans[i]
            pre_i = [[[] for _ in range(ni)] for _ in range(4)]
            for d in range(4):
                for u in range(ni):
                    pre_i[d][ti[d][u]].append(u)
            for j in range(i + 1, k):
                nj = comps[j]["n"]
                gj = comps[j]["goal"]
                tj = trans[j]
                pre_j = [[[] for _ in range(nj)] for _ in range(4)]
                for d in range(4):
                    for u in range(nj):
                        pre_j[d][tj[d][u]].append(u)
                pdist = [-1] * (ni * nj)
                pdist[gi * nj + gj] = 0
                dq = deque([(gi, gj)])
                while dq:
                    ui, uj = dq.popleft()
                    du = pdist[ui * nj + uj] + 1
                    for d in range(4):
                        pi = pre_i[d][ui]
                        pj = pre_j[d][uj]
                        if not pi or not pj:
                            continue
                        for vi in pi:
                            base = vi * nj
                            for vj in pj:
                                code = base + vj
                                if pdist[code] == -1:
                                    pdist[code] = du
                                    dq.append((vi, vj))
                pairs.append((i, j, nj, pdist))

    def heuristic(st: tuple[int, ...]) -> int:
        if all_trees:
            m0 = m1 = m2 = m3 = 0
            for i in range(k):
                u = st[i]
                ni = needs[i]
                v = ni[0][u]
                if v > m0:
                    m0 = v
                v = ni[1][u]
                if v > m1:
                    m1 = v
                v = ni[2][u]
                if v > m2:
                    m2 = v
                v = ni[3][u]
                if v > m3:
                    m3 = v
            h = m0 + m1 + m2 + m3
        else:
            h = max(dists[i][st[i]] for i in range(k))
        if pairs:
            for i, j, nj, pdist in pairs:
                v = pdist[st[i] * nj + st[j]]
                if v > h:
                    h = v
        return h

    h0 = heuristic(start)
    pq = [(h0, 0, start)]
    g_score = {start: 0}
    parent: dict[tuple[int, ...], tuple[tuple[int, ...], int]] = {}

    while pq:
        _, g, state = heapq.heappop(pq)
        if g > g_score[state]:
            continue
        if state == goal:
            # Reconstruct instruction sequence
            seq = []
            cur = state
            while cur != start:
                prev, d = parent[cur]
                seq.append(DIR_CHARS[d])
                cur = prev
            seq.reverse()
            instructions = "".join(seq)
            assert len(instructions) == g
            assert simulate_broadcast(grid, instructions), "Simulated sequence failed!"
            return g, instructions
        ng = g + 1
        for d in range(4):
            nxt = tuple(trans[i][d][state[i]] for i in range(k))
            if nxt not in g_score or ng < g_score[nxt]:
                g_score[nxt] = ng
                parent[nxt] = (state, d)
                heapq.heappush(pq, (ng + heuristic(nxt), ng, nxt))

    raise RuntimeError("No broadcast solution found")


def main() -> None:
    example_regions = parse_regions(EXAMPLE)

    # Verify Part 1 examples
    ex_p1 = [min_instructions_region_part1(g) for g in example_regions]
    assert ex_p1 == [28, 36, 48], f"Unexpected Part 1 example costs: {ex_p1}"
    assert prod(ex_p1) == 48384

    # Verify Part 2 example sequences from puzzle description
    assert simulate_broadcast(example_regions[0], "RRRRDLLLLDDDDRRUURRDD")
    assert simulate_broadcast(example_regions[1], "DDRRRRDDLLDRDRRR")
    assert simulate_broadcast(example_regions[2], "RRRLDLLDDDDRRDDRRRRUULLLUURRRRDDDD")

    # Verify Part 2 example optimal costs
    ex_p2 = [min_instructions_region_part2(g)[0] for g in example_regions]
    assert ex_p2 == [21, 16, 34], f"Unexpected Part 2 example costs: {ex_p2}"

    # Solve puzzle input
    text = Path("inputs/day10/puzzle_input.txt").read_text()
    regions = parse_regions(text)

    p1_costs = [min_instructions_region_part1(g) for g in regions]
    print("Part 1 region costs:", p1_costs)
    print("Part 1 answer:", prod(p1_costs))

    p2_results = [min_instructions_region_part2(g) for g in regions]
    p2_costs = [cost for cost, _ in p2_results]
    print("Part 2 region costs:", p2_costs)
    print("Part 2 answer:", prod(p2_costs))


if __name__ == "__main__":
    main()
