from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import solution  # noqa: E402

PART1_EXAMPLE = """\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""


class TestDay07(unittest.TestCase):
    def test_part1_example(self) -> None:
        self.assertEqual(solution.solve_part1(PART1_EXAMPLE), "10185,13797")

    def test_part2_uncertainty_cancellation_and_cycles(self) -> None:
        # B and C form a coupled linear cycle; M and U remain undetermined ("uncertain"),
        # yet their uncertainty cancels out to uniquely determine X.
        instructions = """\
A is at 100,200
A is between B and C
B is +10,-20 from C
M is between U and B
M is between U and X
"""
        known = solution.solve_determined_locations(solution.parse_instructions(instructions))
        self.assertNotIn("M", known)
        self.assertNotIn("U", known)
        self.assertEqual(solution.solve_part2(instructions), "105,190")


if __name__ == "__main__":
    unittest.main()
