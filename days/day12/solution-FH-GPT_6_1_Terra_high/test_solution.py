import importlib.util
from collections import deque
from pathlib import Path
import unittest

folder = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('solution', folder / 'solution.py')
solution = importlib.util.module_from_spec(spec)
spec.loader.exec_module(solution)
example = (folder.parent / 'part1.md').read_text().split('```text\n', 1)[1].split('```', 1)[0]


def brute_force(text, expansions):
    rooms = solution.parse(text)
    grid = rooms['T'][0]
    for _ in range(expansions):
        grid = [''.join(rooms[c][0][r] for c in row)
                for row in grid for r in range(len(rooms['T'][0]))]
    grid = [''.join(rooms[c][1][r] for c in row)
            for row in grid for r in range(len(rooms['T'][1]))]
    n = len(grid)
    queue = deque((x, 0, 0) for x in range(n) if grid[x][0] == '.')
    seen = {(x, 0) for x, _, _ in queue}
    while queue:
        x, y, d = queue.popleft()
        if y == n - 1:
            return d
        for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (0 <= xx < n and 0 <= yy < n and grid[xx][yy] == '.'
                    and (xx, yy) not in seen):
                seen.add((xx, yy))
                queue.append((xx, yy, d + 1))
    return None


class Tests(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(solution.solve(example, 0), 40)
        self.assertEqual(solution.solve(example, 8), 19472200)

    def test_against_explicit_maps(self):
        for expansions in range(3):
            with self.subTest(expansions=expansions):
                self.assertEqual(solution.solve(example, expansions),
                                 brute_force(example, expansions))


if __name__ == '__main__':
    unittest.main()
