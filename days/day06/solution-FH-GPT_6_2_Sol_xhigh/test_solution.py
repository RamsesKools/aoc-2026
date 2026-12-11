import unittest

from solution import parse_manual, part1, part2


EXAMPLE = """\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""


class SolutionTests(unittest.TestCase):
    def test_part1_example(self):
        self.assertEqual(part1(parse_manual(EXAMPLE)), 6)

    def test_part2_example(self):
        anchors = {1: (11, 20), 2: (10, 22), 3: (12, 20)}
        self.assertEqual(part2(parse_manual(EXAMPLE), anchors, 7), (12, 22))


if __name__ == "__main__":
    unittest.main()
