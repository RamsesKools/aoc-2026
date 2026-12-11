import random
import unittest
from collections import deque

from solution import minimum_moves, solve
from broadcast import minimum_broadcasts, solve_broadcast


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


def brute_force(region):
    rows = region.splitlines()
    paths = {(x, y) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch != "#"}
    start = frozenset((x, y) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch == "@")
    goal = frozenset((x, y) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch == "S")
    queue = deque([(start, 0)])
    seen = {start}
    while queue:
        positions, moves = queue.popleft()
        if positions == goal:
            return moves
        for x, y in positions:
            for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                neighbor = x + dx, y + dy
                if neighbor in paths and neighbor not in positions:
                    new_positions = (positions - {(x, y)}) | {neighbor}
                    if new_positions not in seen:
                        seen.add(new_positions)
                        queue.append((new_positions, moves + 1))
    return None


def brute_broadcast(region):
    rows = region.splitlines()
    paths = {(x, y) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch != "#"}
    start = frozenset((x, y) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch == "@")
    goal = frozenset((x, y) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch == "S")
    queue = deque([(start, 0)])
    seen = {start}
    while queue:
        positions, moves = queue.popleft()
        if positions == goal:
            return moves
        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            updated = set(positions)
            # Move the leading robots first so a following robot can enter a
            # tile vacated in the same broadcast.
            for x, y in sorted(positions, key=lambda p: p[0] * dx + p[1] * dy, reverse=True):
                neighbor = x + dx, y + dy
                if neighbor in paths and neighbor not in updated:
                    updated.remove((x, y))
                    updated.add(neighbor)
            next_positions = frozenset(updated)
            if next_positions not in seen:
                seen.add(next_positions)
                queue.append((next_positions, moves + 1))
    return None


class TestSolution(unittest.TestCase):
    def test_example(self):
        self.assertEqual([minimum_moves(r) for r in EXAMPLE.strip().split("\n\n")], [28, 36, 48])
        self.assertEqual(solve(EXAMPLE), 48384)

    def test_broadcast_example(self):
        self.assertEqual([minimum_broadcasts(r) for r in EXAMPLE.strip().split("\n\n")], [21, 16, 34])
        self.assertEqual(solve_broadcast(EXAMPLE), 21 * 16 * 34)

    def test_broadcast_against_state_search(self):
        rng = random.Random(1010)
        for _ in range(100):
            grids = []
            for _ in range(3):
                points = [(x, y) for y in range(3) for x in range(3)]
                robot, shelter = rng.sample(points, 2)
                grids.append([
                    "".join(
                        "@" if (x, y) == robot else
                        "S" if (x, y) == shelter else
                        "#" if rng.random() < 0.2 else "."
                        for x in range(3)
                    )
                    for y in range(3)
                ])
            region = "\n".join("#".join(grid[y] for grid in grids) for y in range(3))
            expected = brute_broadcast(region)
            if expected is None:
                with self.assertRaises(ValueError):
                    minimum_broadcasts(region)
            else:
                self.assertEqual(minimum_broadcasts(region), expected, region)

    def test_against_collision_aware_search(self):
        rng = random.Random(10)
        for _ in range(200):
            cells = [(x, y) for y in range(3) for x in range(4)]
            rng.shuffle(cells)
            robots = set(cells[:2])
            shelters = set(cells[2:4])
            walls = set(cells[4 : 4 + rng.randrange(5)])
            region = "\n".join(
                "".join(
                    "@" if (x, y) in robots else
                    "S" if (x, y) in shelters else
                    "#" if (x, y) in walls else "."
                    for x in range(4)
                )
                for y in range(3)
            )
            expected = brute_force(region)
            if expected is None:
                with self.assertRaises(ValueError):
                    minimum_moves(region)
            else:
                self.assertEqual(minimum_moves(region), expected, region)


if __name__ == "__main__":
    unittest.main()
