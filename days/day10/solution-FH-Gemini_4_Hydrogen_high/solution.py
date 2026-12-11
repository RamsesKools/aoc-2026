from collections import deque
import heapq
from math import prod
from pathlib import Path


EXAMPLE_INPUT = """\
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
DIR_CHARS = ["U", "D", "L", "R"]


def parse_regions(text: str) -> list[list[str]]:
    return [block.splitlines() for block in text.strip().split("\n\n") if block.strip()]


def min_instructions_part1(grid: list[str]) -> int:
    h, w = len(grid), len(grid[0])
    open_tiles: set[tuple[int, int]] = set()
    robots: list[tuple[int, int]] = []
    shelters: set[tuple[int, int]] = set()

    for r in range(h):
        for c in range(w):
            ch = grid[r][c]
            if ch != "#":
                pos = (r, c)
                open_tiles.add(pos)
                if ch == "@":
                    robots.append(pos)
                elif ch == "S":
                    shelters.add(pos)

    comp_id: dict[tuple[int, int], int] = {}
    comps: list[set[tuple[int, int]]] = []
    for tile in open_tiles:
        if tile in comp_id:
            continue
        cid = len(comps)
        comp: set[tuple[int, int]] = {tile}
        comp_id[tile] = cid
        q = deque([tile])
        while q:
            r, c = q.popleft()
            for dr, dc in DIRS:
                nxt = (r + dr, c + dc)
                if nxt in open_tiles and nxt not in comp_id:
                    comp_id[nxt] = cid
                    comp.add(nxt)
                    q.append(nxt)
        comps.append(comp)

    comp_robots: list[list[tuple[int, int]]] = [[] for _ in comps]
    comp_shelters: list[list[tuple[int, int]]] = [[] for _ in comps]
    for rob in robots:
        comp_robots[comp_id[rob]].append(rob)
    for sh in shelters:
        comp_shelters[comp_id[sh]].append(sh)

    total = 0
    for cid in range(len(comps)):
        robs = comp_robots[cid]
        shs = set(comp_shelters[cid])
        if not robs:
            continue
        if len(robs) == 1:
            start = robs[0]
            dist = {start: 0}
            q = deque([start])
            found = None
            while q:
                r, c = q.popleft()
                if (r, c) in shs:
                    found = dist[(r, c)]
                    break
                for dr, dc in DIRS:
                    nxt = (r + dr, c + dc)
                    if nxt in comps[cid] and nxt not in dist:
                        dist[nxt] = dist[(r, c)] + 1
                        q.append(nxt)
            if found is None:
                raise ValueError("Robot cannot reach any shelter")
            total += found
        else:
            start_state = tuple(sorted(robs))
            q = deque([start_state])
            dist_state = {start_state: 0}
            found = None
            while q:
                state = q.popleft()
                d = dist_state[state]
                if all(pos in shs for pos in state):
                    found = d
                    break
                occ = set(state)
                for idx, (r, c) in enumerate(state):
                    for dr, dc in DIRS:
                        nxt = (r + dr, c + dc)
                        if nxt in comps[cid] and nxt not in occ:
                            nxt_state = tuple(sorted(state[:idx] + (nxt,) + state[idx + 1 :]))
                            if nxt_state not in dist_state:
                                dist_state[nxt_state] = d + 1
                                q.append(nxt_state)
            if found is None:
                raise ValueError("Robots cannot all reach shelters")
            total += found
    return total


def _pair_distances(
    trans_i: list[list[int]],
    trans_j: list[list[int]],
    goal_i: int,
    goal_j: int,
) -> list[int]:
    ni = len(trans_i)
    nj = len(trans_j)
    revi = [[[] for _ in range(4)] for _ in range(ni)]
    for u in range(ni):
        for d in range(4):
            revi[trans_i[u][d]][d].append(u)
    revj = [[[] for _ in range(4)] for _ in range(nj)]
    for u in range(nj):
        for d in range(4):
            revj[trans_j[u][d]][d].append(u)

    dist = [-1] * (ni * nj)
    dist[goal_i * nj + goal_j] = 0
    dq = deque([(goal_i, goal_j)])
    while dq:
        ui, uj = dq.popleft()
        nd = dist[ui * nj + uj] + 1
        for d in range(4):
            for pi in revi[ui][d]:
                base = pi * nj
                for pj in revj[uj][d]:
                    idx = base + pj
                    if dist[idx] == -1:
                        dist[idx] = nd
                        dq.append((pi, pj))
    return dist


def min_instructions_part2(grid: list[str]) -> tuple[int, str]:
    h, w = len(grid), len(grid[0])
    open_tiles: set[tuple[int, int]] = set()
    robots: list[tuple[int, int]] = []
    shelters: set[tuple[int, int]] = set()

    for r in range(h):
        for c in range(w):
            ch = grid[r][c]
            if ch != "#":
                pos = (r, c)
                open_tiles.add(pos)
                if ch == "@":
                    robots.append(pos)
                elif ch == "S":
                    shelters.add(pos)

    # Extract each robot's connected component and verify disjointness & single shelter
    trans_list: list[list[list[int]]] = []
    dist1_list: list[list[int]] = []
    start_ids: list[int] = []
    goal_ids: list[int] = []
    seen_global: set[tuple[int, int]] = set()

    for r0, c0 in robots:
        if (r0, c0) in seen_global:
            raise ValueError("Multiple robots in the same connected component are not supported")
        q = deque([(r0, c0)])
        seen = {(r0, c0)}
        tiles: list[tuple[int, int]] = []
        comp_shelters: list[tuple[int, int]] = []
        while q:
            r, c = q.popleft()
            tiles.append((r, c))
            if (r, c) in shelters:
                comp_shelters.append((r, c))
            for dr, dc in DIRS:
                nxt = (r + dr, c + dc)
                if nxt in open_tiles and nxt not in seen:
                    seen.add(nxt)
                    q.append(nxt)
        seen_global.update(seen)
        if len(comp_shelters) != 1:
            raise ValueError(f"Expected 1 shelter in component, got {len(comp_shelters)}")

        idx_map = {pos: idx for idx, pos in enumerate(tiles)}
        n = len(tiles)
        trans = [[0] * 4 for _ in range(n)]
        for idx, (r, c) in enumerate(tiles):
            for d, (dr, dc) in enumerate(DIRS):
                trans[idx][d] = idx_map.get((r + dr, c + dc), idx)

        g_id = idx_map[comp_shelters[0]]
        rev = [[] for _ in range(n)]
        for u in range(n):
            for d in range(4):
                rev[trans[u][d]].append(u)
        dist1 = [-1] * n
        dist1[g_id] = 0
        dq = deque([g_id])
        while dq:
            u = dq.popleft()
            for p in rev[u]:
                if dist1[p] == -1:
                    dist1[p] = dist1[u] + 1
                    dq.append(p)

        trans_list.append(trans)
        dist1_list.append(dist1)
        start_ids.append(idx_map[(r0, c0)])
        goal_ids.append(g_id)

    k = len(robots)
    start = tuple(start_ids)
    goal = tuple(goal_ids)
    if start == goal:
        return 0, ""

    pairs: list[tuple[int, int, list[int], int]] = []
    for i in range(k):
        for j in range(i + 1, k):
            pdist = _pair_distances(trans_list[i], trans_list[j], goal[i], goal[j])
            pairs.append((i, j, pdist, len(trans_list[j])))

    def heuristic(state: tuple[int, ...]) -> int:
        val = 0
        for i in range(k):
            d = dist1_list[i][state[i]]
            if d < 0:
                return -1
            if d > val:
                val = d
        for i, j, pdist, nj in pairs:
            d = pdist[state[i] * nj + state[j]]
            if d < 0:
                return -1
            if d > val:
                val = d
        return val

    h0 = heuristic(start)
    if h0 < 0:
        raise ValueError("Goal unreachable")

    pq: list[tuple[int, int, tuple[int, ...]]] = [(h0, 0, start)]
    g_score: dict[tuple[int, ...], int] = {start: 0}
    parent: dict[tuple[int, ...], tuple[tuple[int, ...] | None, int]] = {start: (None, -1)}

    while pq:
        _, g, state = heapq.heappop(pq)
        if state == goal:
            seq = []
            cur: tuple[int, ...] | None = state
            while cur is not None:
                prev, d = parent[cur]
                if prev is not None:
                    seq.append(DIR_CHARS[d])
                cur = prev
            seq.reverse()
            return g, "".join(seq)

        if g > g_score.get(state, 10**9):
            continue

        ng = g + 1
        for d in range(4):
            nxt = tuple(trans_list[i][state[i]][d] for i in range(k))
            if nxt == state:
                continue
            if ng < g_score.get(nxt, 10**9):
                hn = heuristic(nxt)
                if hn < 0:
                    continue
                g_score[nxt] = ng
                parent[nxt] = (state, d)
                heapq.heappush(pq, (ng + hn, ng, nxt))

    raise ValueError("No broadcast instruction sequence found")


def verify_broadcast_sequence(grid: list[str], seq: str) -> None:
    char_to_dir = {ch: d for ch, d in zip(DIR_CHARS, DIRS)}
    h, w = len(grid), len(grid[0])
    robots = [(r, c) for r in range(h) for c in range(w) if grid[r][c] == "@"]
    shelters = {(r, c) for r in range(h) for c in range(w) if grid[r][c] == "S"}

    for ch in seq:
        dr, dc = char_to_dir[ch]
        nxt_robots = []
        for r, c in robots:
            nr, nc = r + dr, c + dc
            if 0 <= nr < h and 0 <= nc < w and grid[nr][nc] != "#":
                nxt_robots.append((nr, nc))
            else:
                nxt_robots.append((r, c))
        assert len(set(nxt_robots)) == len(nxt_robots), "Robot collision!"
        robots = nxt_robots

    assert all(pos in shelters for pos in robots), "Not all robots ended in shelters!"


def solve_part1(text: str) -> int:
    return prod(min_instructions_part1(r) for r in parse_regions(text))


def solve_part2(text: str) -> int:
    total = 1
    for r in parse_regions(text):
        cnt, seq = min_instructions_part2(r)
        verify_broadcast_sequence(r, seq)
        total *= cnt
    return total


def main() -> None:
    ex_regions = parse_regions(EXAMPLE_INPUT)
    ex1 = [min_instructions_part1(r) for r in ex_regions]
    assert ex1 == [28, 36, 48], f"Unexpected Part 1 example counts: {ex1}"
    assert solve_part1(EXAMPLE_INPUT) == 48384

    ex2 = []
    for r in ex_regions:
        cnt, seq = min_instructions_part2(r)
        verify_broadcast_sequence(r, seq)
        ex2.append(cnt)
    assert ex2 == [21, 16, 34], f"Unexpected Part 2 example counts: {ex2}"
    assert prod(ex2) == 11424

    text = Path("inputs/day10/puzzle_input.txt").read_text()
    regions = parse_regions(text)

    counts1 = [min_instructions_part1(r) for r in regions]
    ans1 = prod(counts1)
    print(f"Part 1 region counts: {counts1}")
    print(f"Part 1: {ans1}")

    counts2 = []
    for r in regions:
        cnt, seq = min_instructions_part2(r)
        verify_broadcast_sequence(r, seq)
        counts2.append(cnt)
    ans2 = prod(counts2)
    print(f"Part 2 region counts: {counts2}")
    print(f"Part 2: {ans2}")


if __name__ == "__main__":
    main()
