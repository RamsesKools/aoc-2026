from __future__ import annotations

import heapq
from collections import deque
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
#########################"""


def parse_regions(text: str) -> list[list[str]]:
    return [block.splitlines() for block in text.strip().split("\n\n") if block.strip()]


def min_instructions_region(grid: list[str]) -> int:
    rows = len(grid)
    cols = len(grid[0])
    robots: list[tuple[int, int]] = []
    shelters: set[tuple[int, int]] = set()
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == "@":
                robots.append((r, c))
            elif ch == "S":
                shelters.add((r, c))

    # Group connected components of walkable tiles.
    visited_comp: set[tuple[int, int]] = set()
    total_moves = 0

    for start in robots:
        if start in visited_comp:
            continue
        comp_robots: list[tuple[int, int]] = []
        comp_shelters: list[tuple[int, int]] = []
        q = deque([start])
        visited_comp.add(start)
        while q:
            r, c = q.popleft()
            if grid[r][c] == "@":
                comp_robots.append((r, c))
            elif grid[r][c] == "S":
                comp_shelters.append((r, c))
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and (nr, nc) not in visited_comp:
                    visited_comp.add((nr, nc))
                    q.append((nr, nc))

        if len(comp_robots) == 1 and len(comp_shelters) == 1:
            # Single robot and shelter in this component: shortest path distance.
            target = comp_shelters[0]
            dist = {comp_robots[0]: 0}
            dq = deque([comp_robots[0]])
            while dq:
                r, c = dq.popleft()
                if (r, c) == target:
                    total_moves += dist[(r, c)]
                    break
                for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and (nr, nc) not in dist:
                        dist[(nr, nc)] = dist[(r, c)] + 1
                        dq.append((nr, nc))
        else:
            # General multi-robot BFS within the component when multiple robots share space.
            target_set = set(comp_shelters)
            init_state = tuple(sorted(comp_robots))
            seen = {init_state: 0}
            dq = deque([init_state])
            found = None
            while dq:
                state = dq.popleft()
                steps = seen[state]
                if all(pos in target_set for pos in state):
                    found = steps
                    break
                occ = set(state)
                for i, (r, c) in enumerate(state):
                    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nr, nc = r + dr, c + dc
                        if (
                            0 <= nr < rows
                            and 0 <= nc < cols
                            and grid[nr][nc] != "#"
                            and (nr, nc) not in occ
                        ):
                            nxt = tuple(sorted(state[:i] + ((nr, nc),) + state[i + 1 :]))
                            if nxt not in seen:
                                seen[nxt] = steps + 1
                                dq.append(nxt)
            if found is None:
                raise RuntimeError("No solution found for component")
            total_moves += found

    return total_moves


def min_broadcast_region(grid: list[str], return_path: bool = False) -> int | tuple[int, str]:
    rows = len(grid)
    cols = len(grid[0])
    robots = [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "@"]
    dirs = ((-1, 0), (1, 0), (0, -1), (0, 1))
    dir_chars = ("U", "D", "L", "R")

    rob_ids: list[int] = []
    sh_ids: list[int] = []
    transitions: list[list[tuple[int, int, int, int]]] = []
    dists: list[list[int]] = []

    for rob in robots:
        vis = {rob}
        nodes = [rob]
        q = deque([rob])
        while q:
            r, c = q.popleft()
            for dr, dc in dirs:
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and (nr, nc) not in vis:
                    vis.add((nr, nc))
                    nodes.append((nr, nc))
                    q.append((nr, nc))

        nid = {pos: idx for idx, pos in enumerate(nodes)}
        comp_robots = [pos for pos in nodes if grid[pos[0]][pos[1]] == "@"]
        comp_shelters = [pos for pos in nodes if grid[pos[0]][pos[1]] == "S"]
        if len(comp_robots) != 1 or len(comp_shelters) != 1:
            raise ValueError("Expected one robot and one shelter per connected component")

        sid = nid[comp_shelters[0]]
        tr: list[tuple[int, int, int, int]] = []
        for r, c in nodes:
            tr.append(
                tuple(
                    nid[(r + dr, c + dc)] if (r + dr, c + dc) in nid else nid[(r, c)]
                    for dr, dc in dirs
                )  # type: ignore[arg-type]
            )

        dist = [-1] * len(nodes)
        dist[sid] = 0
        dq = deque([sid])
        while dq:
            u = dq.popleft()
            r, c = nodes[u]
            for dr, dc in dirs:
                nr, nc = r + dr, c + dc
                if (nr, nc) in nid:
                    v = nid[(nr, nc)]
                    if dist[v] == -1:
                        dist[v] = dist[u] + 1
                        dq.append(v)

        rob_ids.append(nid[rob])
        sh_ids.append(sid)
        transitions.append(tr)
        dists.append(dist)

    k = len(robots)
    start = tuple(rob_ids)
    goal = tuple(sh_ids)
    h0 = max(dists[i][start[i]] for i in range(k))
    pq: list[tuple[int, int, tuple[int, ...]]] = [(h0, 0, start)]
    best_g: dict[tuple[int, ...], int] = {start: 0}
    parent: dict[tuple[int, ...], tuple[tuple[int, ...], int]] = {}

    while pq:
        _, g, state = heapq.heappop(pq)
        if state == goal:
            if not return_path:
                return g
            moves: list[str] = []
            cur = state
            while cur != start:
                prev, d = parent[cur]
                moves.append(dir_chars[d])
                cur = prev
            moves.reverse()
            return g, "".join(moves)
        if g > best_g.get(state, 10**9):
            continue
        ng = g + 1
        for d in range(4):
            nxt = tuple(transitions[i][state[i]][d] for i in range(k))
            if ng < best_g.get(nxt, 10**9):
                best_g[nxt] = ng
                if return_path:
                    parent[nxt] = (state, d)
                nh = max(dists[i][nxt[i]] for i in range(k))
                heapq.heappush(pq, (ng + nh, ng, nxt))

    raise RuntimeError("No broadcast sequence found")


def simulate_broadcast(grid: list[str], seq: str) -> bool:
    rows = len(grid)
    cols = len(grid[0])
    dir_map = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
    pos = [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "@"]
    shelters = {(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "S"}

    for ch in seq:
        dr, dc = dir_map[ch]
        new_pos = []
        for r, c in pos:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#":
                new_pos.append((nr, nc))
            else:
                new_pos.append((r, c))
        if len(set(new_pos)) != len(new_pos):
            return False
        pos = new_pos

    return all(p in shelters for p in pos) and len(set(pos)) == len(pos)


def solve_part1(text: str) -> int:
    regions = parse_regions(text)
    return prod(min_instructions_region(region) for region in regions)


def solve_part2(text: str) -> int:
    regions = parse_regions(text)
    total_prod = 1
    for region in regions:
        steps, seq = min_broadcast_region(region, return_path=True)  # type: ignore[misc]
        assert simulate_broadcast(region, seq)
        total_prod *= steps
    return total_prod


def run_tests() -> None:
    ex_regions = parse_regions(EXAMPLE)
    assert [min_instructions_region(r) for r in ex_regions] == [28, 36, 48]
    assert solve_part1(EXAMPLE) == 48384
    assert [min_broadcast_region(r) for r in ex_regions] == [21, 16, 34]
    assert solve_part2(EXAMPLE) == 21 * 16 * 34


def main() -> None:
    run_tests()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day10" / "puzzle_input.txt"
    text = input_path.read_text()
    print(f"Part 1: {solve_part1(text)}")
    print(f"Part 2: {solve_part2(text)}")


if __name__ == "__main__":
    main()
