import random
import unittest

from solution import solve, solve_part2


EXAMPLE = """\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""


class TestSolve(unittest.TestCase):
    def test_example(self):
        self.assertEqual(solve(EXAMPLE), 6)

    def test_part2_example(self):
        self.assertEqual(solve_part2(EXAMPLE, {1: (11, 20), 2: (10, 22), 3: (12, 20)}, 7), (12, 22))

    def test_part2_all_orientations(self):
        rng = random.Random(12)
        for side in (3, 5, 7):
            labels = rng.sample(range(1, 100000), side * side)
            edges = []
            for y in range(side):
                for x in range(side):
                    if x + 1 < side:
                        edges.append(f"{labels[y * side + x]}-{labels[y * side + x + 1]}")
                    if y + 1 < side:
                        edges.append(f"{labels[y * side + x]}-{labels[(y + 1) * side + x]}")
            for swap in (False, True):
                for sx in (-1, 1):
                    for sy in (-1, 1):
                        def position(x, y):
                            if swap:
                                x, y = y, x
                            return sx * x + 11, sy * y + 20
                        anchors = {labels[0]: position(0, 0), labels[1]: position(1, 0),
                                   labels[side]: position(0, 1)}
                        for x, y in ((0, 0), (side - 1, side - 1), (side // 2, side // 2)):
                            with self.subTest(side=side, swap=swap, sx=sx, sy=sy, x=x, y=y):
                                self.assertEqual(solve_part2("\n".join(edges), anchors, labels[y * side + x]), position(x, y))

    def test_shuffled_grids(self):
        rng = random.Random(6)
        for side in (3, 5, 7, 9):
            for _ in range(10):
                labels = rng.sample(range(1, 100000), side * side)
                edges = []
                for y in range(side):
                    for x in range(side):
                        for dx, dy in ((1, 0), (0, 1)):
                            if x + dx < side and y + dy < side:
                                a = labels[y * side + x]
                                b = labels[(y + dy) * side + x + dx]
                                if rng.randrange(2):
                                    a, b = b, a
                                edges.append(f"{a}-{b}")
                rng.shuffle(edges)
                with self.subTest(side=side):
                    self.assertEqual(solve("\n".join(edges)), labels[(side // 2) * side + side // 2])


if __name__ == "__main__":
    unittest.main()
