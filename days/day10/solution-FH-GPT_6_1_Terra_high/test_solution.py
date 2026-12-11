import random
import unittest
from collections import deque
from pathlib import Path

from solution import minimum_broadcast, minimum_instructions, solve, solve_broadcast


class TestSolution(unittest.TestCase):
    def test_examples(self):
        puzzle = (Path(__file__).resolve().parents[1] / "part1.md").read_text()
        sample = puzzle.split("```text\n", 1)[1].split("\n```", 1)[0]
        regions = sample.split("\n\n")
        self.assertEqual([minimum_instructions(r) for r in regions], [28, 36, 48])
        self.assertEqual(solve(sample), 48384)

    def test_against_state_space_search(self):
        rng = random.Random(202610)
        for _ in range(1000):
            width = height = 4
            cells = [(x, y) for y in range(height) for x in range(width)]
            walkable = {p for p in cells if rng.random() < 0.75}
            if len(walkable) < 6:
                continue
            n = rng.randrange(1, 4)
            # In actual puzzle maps starting positions and shelters are distinct.
            chosen = rng.sample(sorted(walkable), 2 * n)
            robots, shelters = frozenset(chosen[:n]), frozenset(chosen[n:])
            rows = []
            for y in range(height):
                rows.append(''.join('@' if (x, y) in robots else 'S' if (x, y) in shelters
                                    else '.' if (x, y) in walkable else '#'
                                    for x in range(width)))
            region = '\n'.join(rows)
            q = deque([(robots, 0)])
            seen = {robots}
            expected = None
            while q:
                state, steps = q.popleft()
                if state == shelters:
                    expected = steps
                    break
                for x, y in state:
                    for p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if p in walkable and p not in state:
                            new_state = state - {(x, y)} | {p}
                            if new_state not in seen:
                                seen.add(new_state)
                                q.append((new_state, steps + 1))
            if expected is None:
                with self.assertRaises(ValueError, msg=region):
                    minimum_instructions(region)
            else:
                self.assertEqual(minimum_instructions(region), expected, region)

    def test_broadcast_examples(self):
        puzzle = (Path(__file__).resolve().parents[1] / "part1.md").read_text()
        sample = puzzle.split("```text\n", 1)[1].split("\n```", 1)[0]
        regions = sample.split("\n\n")
        self.assertEqual([minimum_broadcast(r) for r in regions], [21, 16, 34])
        self.assertEqual(solve_broadcast(sample), 21 * 16 * 34)

    def test_broadcast_against_brute_force(self):
        rng = random.Random(20261210)
        for _ in range(500):
            grids = []
            for _ in range(rng.randint(1, 4)):
                cells = {(rng.randrange(3), rng.randrange(3))}
                while len(cells) < rng.randint(2, 8):
                    x, y = rng.choice(sorted(cells))
                    dx, dy = rng.choice([(-1, 0), (1, 0), (0, -1), (0, 1)])
                    if 0 <= x + dx < 3 and 0 <= y + dy < 3:
                        cells.add((x + dx, y + dy))
                start, goal = rng.sample(sorted(cells), 2)
                grids.append([''.join('@' if (x, y) == start else 'S' if (x, y) == goal
                                      else '.' if (x, y) in cells else '#'
                                      for x in range(3)) for y in range(3)])
            rows = ['#' + '#'.join(grid[y] for grid in grids) + '#' for y in range(3)]
            region = '\n'.join(rows)
            open_tiles = {(x, y) for y, row in enumerate(rows) for x, tile in enumerate(row)
                          if tile in '.@S'}
            starts = tuple((x, y) for y, row in enumerate(rows) for x, tile in enumerate(row)
                           if tile == '@')
            goals = frozenset((x, y) for y, row in enumerate(rows) for x, tile in enumerate(row)
                              if tile == 'S')
            q = deque([(starts, 0)])
            seen = {starts}
            expected = None
            while q:
                state, steps = q.popleft()
                if frozenset(state) == goals:
                    expected = steps
                    break
                for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    new = tuple((x + dx, y + dy) if (x + dx, y + dy) in open_tiles else (x, y)
                                for x, y in state)
                    if new not in seen:
                        seen.add(new)
                        q.append((new, steps + 1))
            if expected is None:
                with self.assertRaises(ValueError, msg=region):
                    minimum_broadcast(region)
            else:
                self.assertEqual(minimum_broadcast(region), expected, region)


if __name__ == '__main__':
    unittest.main()
