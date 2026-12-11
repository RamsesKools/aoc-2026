import random
from itertools import combinations
import unittest

from solution import count_all_squares, count_squares


class SquareTests(unittest.TestCase):
    def test_examples(self):
        examples = [
            ("#...#\n.....\n.....\n.....\n#...#", 1),
            (".#..#\n.....\n.....\n.#..#\n.....", 1),
            (".....\n.....\n.##..\n.##..\n.....", 1),
            ("#.###\n.##.#\n##.##\n.#.#.\n.##.#", 1),
            ("#..#\n.##.\n.##.\n#..#", 2),
            ("#...#\n.....\n..#.#\n.....\n#.#.#", 2),
            ("#...#..\n.......\n..#...#\n.......\n#...#..\n.......\n..#...#", 2),
            (".##..\n.##.#\n.....\n#.##.\n..##.", 2),
            ("#.#.#\n.....\n#.#.#\n.....\n#.#.#", 5),
            ("#####\n#####\n#####\n#####\n#####", 30),
        ]
        for grid, expected in examples:
            with self.subTest(grid=grid):
                self.assertEqual(count_squares(grid), expected)

    def test_random_against_brute_force(self):
        rng = random.Random(3)
        for height in range(1, 10):
            for width in range(1, 10):
                for _ in range(10):
                    grid = ["".join(rng.choice(".#") for _ in range(width)) for _ in range(height)]
                    expected = sum(
                        all(grid[yy][xx] == "#" for yy, xx in ((y, x), (y, x + d), (y + d, x), (y + d, x + d)))
                        for d in range(1, min(width, height))
                        for y in range(height - d)
                        for x in range(width - d)
                    )
                    self.assertEqual(count_squares("\n".join(grid)), expected)


class RotatedSquareTests(unittest.TestCase):
    def test_examples(self):
        examples = [
            ("#...#\n.....\n.....\n.....\n#...#", 1),
            (".#...\n....#\n.....\n#....\n...#.", 1),
            ("..#..\n.....\n#...#\n.....\n..#..", 1),
            ("....#..\n.......\n#......\n.......\n......#\n.......\n..#....", 1),
            ("#..#..#\n.......\n.......\n#..#..#\n.......\n.......\n#..#..#", 6),
            ("..#....\n....#..\n.#....#\n...#...\n#....#.\n..#....\n....#..", 6),
            ("#.###\n.##.#\n##.##\n.#.#.\n.##.#", 5),
            ("\n".join(["#######"] * 7), 196),
        ]
        for grid, expected in examples:
            with self.subTest(grid=grid):
                self.assertEqual(count_all_squares(grid), expected)

    def test_random_against_diagonals(self):
        rng = random.Random(30)
        for height in range(1, 10):
            for width in range(1, 10):
                for _ in range(10):
                    grid = ["".join(rng.choice(".#") for _ in range(width)) for _ in range(height)]
                    trees = {(x, y) for y, row in enumerate(grid) for x, c in enumerate(row) if c == "#"}
                    diagonal_count = 0
                    for (x1, y1), (x2, y2) in combinations(trees, 2):
                        # Rotate the half-diagonal by 90 degrees about its midpoint.
                        x3, y3 = x1 + x2 + y1 - y2, y1 + y2 + x2 - x1
                        x4, y4 = x1 + x2 - y1 + y2, y1 + y2 - x2 + x1
                        if any(v % 2 for v in (x3, y3, x4, y4)):
                            continue
                        if (x3 // 2, y3 // 2) in trees and (x4 // 2, y4 // 2) in trees:
                            diagonal_count += 1
                    self.assertEqual(diagonal_count % 2, 0)
                    self.assertEqual(count_all_squares("\n".join(grid)), diagonal_count // 2)


if __name__ == "__main__":
    unittest.main()
