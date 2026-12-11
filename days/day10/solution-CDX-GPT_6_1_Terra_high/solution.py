#!/usr/bin/env python3
"""Find the minimum number of robot moves in each region."""

from collections import deque
from functools import lru_cache
from math import prod
from pathlib import Path
import sys

from broadcast import solve_broadcast


def minimum_moves(region: str) -> int:
    rows = region.splitlines()
    paths = {
        (x, y)
        for y, row in enumerate(rows)
        for x, char in enumerate(row)
        if char in ".@S"
    }
    robots = [
        (x, y)
        for y, row in enumerate(rows)
        for x, char in enumerate(row)
        if char == "@"
    ]
    shelters = [
        (x, y)
        for y, row in enumerate(rows)
        for x, char in enumerate(row)
        if char == "S"
    ]
    if len(robots) != len(shelters):
        raise ValueError("expected equal numbers of robots and shelters")

    distances = []
    for start in robots:
        queue = deque([start])
        steps = {start: 0}
        while queue:
            x, y = queue.popleft()
            for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                neighbor = x + dx, y + dy
                if neighbor in paths and neighbor not in steps:
                    steps[neighbor] = steps[x, y] + 1
                    queue.append(neighbor)
        distances.append([steps.get(shelter) for shelter in shelters])

    @lru_cache(maxsize=None)
    def assign(robot: int, used: int) -> int | None:
        if robot == len(robots):
            return 0
        best = None
        for i, distance in enumerate(distances[robot]):
            if used & (1 << i) or distance is None:
                continue
            rest = assign(robot + 1, used | (1 << i))
            if rest is not None:
                total = distance + rest
                best = total if best is None else min(best, total)
        return best

    # Robots are interchangeable. An optimal assignment defines a flow from
    # the initial positions to the shelters. Remove any flow cycles; then
    # whenever a shelter is empty, some flow edge leads from an occupied
    # position to an empty one, so the flow can be executed move by move.
    result = assign(0, 0)
    if result is None:
        raise ValueError("no assignment can reach all shelters")
    return result


def solve(text: str) -> int:
    return prod(minimum_moves(region) for region in text.strip().split("\n\n"))


if __name__ == "__main__":
    default_input = Path(__file__).resolve().parents[3] / "inputs/day10/puzzle_input.txt"
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else default_input
    text = input_path.read_text()
    print(f"Part 1: {solve(text)}", flush=True)
    print(f"Part 2: {solve_broadcast(text)}")
