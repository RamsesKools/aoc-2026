"""Day 10: Icy Expanse.

Robots are interchangeable (any robot may end in any shelter), so the fewest
instructions for a region is the minimum cost matching of robots to shelters,
using shortest path distances. Robots blocking each other never adds cost: if
one is in another's way, they can trade destinations.
"""

from collections import deque
from math import prod
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "inputs" / "day10" / "puzzle_input.txt"

Pos = tuple[int, int]


def parse(text: str) -> list[list[str]]:
    return [block.splitlines() for block in text.strip("\n").split("\n\n")]


def find(grid: list[str], char: str) -> list[Pos]:
    return [(r, c) for r, row in enumerate(grid) for c, x in enumerate(row) if x == char]


def distances(grid: list[str], start: Pos) -> dict[Pos, int]:
    dist = {start: 0}
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if (
                0 <= nr < len(grid)
                and 0 <= nc < len(grid[nr])
                and grid[nr][nc] != "#"
                and (nr, nc) not in dist
            ):
                dist[nr, nc] = dist[r, c] + 1
                queue.append((nr, nc))
    return dist


def min_assignment(cost: list[list[float]]) -> int:
    """Hungarian algorithm for rows <= columns."""
    n, m = len(cost), len(cost[0])
    inf = float("inf")
    u = [0] * (n + 1)
    v = [0] * (m + 1)
    match = [0] * (m + 1)
    way = [0] * (m + 1)
    for i in range(1, n + 1):
        match[0] = i
        j0 = 0
        slack = [inf] * (m + 1)
        used = [False] * (m + 1)
        while match[j0]:
            used[j0] = True
            i0, delta, j1 = match[j0], inf, 0
            for j in range(1, m + 1):
                if used[j]:
                    continue
                reduced = cost[i0 - 1][j - 1] - u[i0] - v[j]
                if reduced < slack[j]:
                    slack[j], way[j] = reduced, j0
                if slack[j] < delta:
                    delta, j1 = slack[j], j
            assert delta < inf, "no way to shelter every robot"
            for j in range(m + 1):
                if used[j]:
                    u[match[j]] += delta
                    v[j] -= delta
                else:
                    slack[j] -= delta
            j0 = j1
        while j0:
            match[j0] = match[way[j0]]
            j0 = way[j0]
    return sum(cost[match[j] - 1][j - 1] for j in range(1, m + 1) if match[j])


def fewest_instructions(grid: list[str]) -> int:
    robots, shelters = find(grid, "@"), find(grid, "S")
    assert len(robots) <= len(shelters)
    cost = []
    for robot in robots:
        dist = distances(grid, robot)
        cost.append([dist.get(s, float("inf")) for s in shelters])
    return int(min_assignment(cost))


def solve(text: str) -> int:
    return prod(fewest_instructions(region) for region in parse(text))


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


if __name__ == "__main__":
    assert [fewest_instructions(g) for g in parse(EXAMPLE)] == [28, 36, 48]
    assert solve(EXAMPLE) == 48384

    text = INPUT.read_text()
    print("Per region:", [fewest_instructions(g) for g in parse(text)])
    print("Part 1:", solve(text))

    import part2  # imports from this module, so it can't go at the top

    print("Part 2:", part2.solve(parse(text)))
