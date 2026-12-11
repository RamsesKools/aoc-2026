"""Day 10 part 2: broadcast mode.

Every instruction moves all robots of a region in the same direction. A robot
moves only if its target tile is open (not crystal) and not already taken by
another robot; if two robots would enter the same tile, that instruction is not
allowed. The search runs A* over sorted joint robot positions (robots are
interchangeable for the goal). The heuristic is the largest distance from any
robot to its nearest shelter, which never overestimates because one instruction
moves each robot at most one tile.
"""

import heapq
import sys
from collections import deque
from pathlib import Path

from solution import parse_regions

DEFAULT_INPUT = Path(__file__).resolve().parents[3] / "inputs" / "day10" / "puzzle_input.txt"
DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def min_broadcast(region: list[str]) -> int:
    height = len(region)
    width = max(len(row) for row in region)
    grid = [row.ljust(width, "#") for row in region]

    def open_(r: int, c: int) -> bool:
        return 0 <= r < height and 0 <= c < width and grid[r][c] != "#"

    robots: list[tuple[int, int]] = []
    shelters: set[tuple[int, int]] = set()
    for r in range(height):
        for c in range(width):
            if grid[r][c] == "@":
                robots.append((r, c))
            elif grid[r][c] == "S":
                shelters.add((r, c))
    if not robots:
        return 0

    # Lower bound per tile: BFS distance to the nearest shelter.
    h_dist: dict[tuple[int, int], int] = {s: 0 for s in shelters}
    queue = deque(shelters)
    while queue:
        r, c = queue.popleft()
        for dr, dc in DIRS:
            n = (r + dr, c + dc)
            if open_(*n) and n not in h_dist:
                h_dist[n] = h_dist[(r, c)] + 1
                queue.append(n)

    def heuristic(state: tuple[tuple[int, int], ...]) -> int:
        return max(h_dist.get(p, 0) for p in state)

    def is_goal(state: tuple[tuple[int, int], ...]) -> bool:
        return all(p in shelters for p in state)

    def successors(state: tuple[tuple[int, int], ...]):
        occupied = set(state)
        for dr, dc in DIRS:
            targets = []
            for r, c in state:
                t = (r + dr, c + dc)
                targets.append(t if open_(*t) and t not in occupied else (r, c))
            # Two robots may not end on the same tile: reject this instruction.
            if len(set(targets)) != len(targets):
                continue
            yield tuple(sorted(targets))

    start = tuple(sorted(robots))
    if is_goal(start):
        return 0
    best_g = {start: 0}
    heap = [(heuristic(start), 0, start)]
    while heap:
        _, g, state = heapq.heappop(heap)
        if best_g.get(state, float("inf")) < g:
            continue
        for nxt in successors(state):
            ng = g + 1
            if is_goal(nxt):
                return ng
            if best_g.get(nxt, float("inf")) <= ng:
                continue
            best_g[nxt] = ng
            heapq.heappush(heap, (ng + heuristic(nxt), ng, nxt))
    raise ValueError("no broadcast solution")


def solve(text: str) -> int:
    product = 1
    for region in parse_regions(text):
        product *= min_broadcast(region)
    return product


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_INPUT
    print(solve(path.read_text()))


if __name__ == "__main__":
    main()
