from pathlib import Path
import re
import unittest

from solution import count_all_squares, count_squares


class Examples(unittest.TestCase):
    def test_part_one(self):
        puzzle = Path(__file__).resolve().parents[1] / 'part1.md'
        examples = re.findall(r'```\n([.#\n]+)```', puzzle.read_text())
        expected = [1] * 4 + [2] * 4 + [5, 30]
        for grid, count in zip(examples, expected, strict=True):
            with self.subTest(grid=grid):
                self.assertEqual(count_squares(grid), count)

    def test_part_two(self):
        puzzle = Path(__file__).resolve().parents[1] / 'part2.md'
        examples = re.findall(r'```\n([.#\n]+)```', puzzle.read_text())
        expected = [1] * 4 + [6, 6, 5, 196]
        for grid, count in zip(examples, expected, strict=True):
            with self.subTest(grid=grid):
                self.assertEqual(count_all_squares(grid), count)


if __name__ == '__main__':
    unittest.main()
