from fractions import Fraction
import unittest

from solution import locate


class LocateTests(unittest.TestCase):
    def test_example(self):
        self.assertEqual(locate("""\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""), (10185, 13797))

    def test_exact_fractions(self):
        self.assertEqual(locate("""\
SHOVEL is between A and B
A is between C and D
B is at -1,0
C is at 0,1
D is at 1,2
"""), (Fraction(-1, 4), Fraction(3, 4)))

    def test_multiple_definitions_and_inverse(self):
        self.assertEqual(locate("""\
A is at 8,6
A is between B and SHOVEL
B is +2,+1 from C
C is at 1,1
A is +7,+5 from C
"""), (13, 10))

    def test_elimination_with_free_variables(self):
        self.assertEqual(locate("""\
SHOVEL is between A and B
A is between SHOVEL and C
B is between SHOVEL and D
C is at 2,4
D is at 6,8
G is +1,+1 from H
"""), (4, 6))

    def test_self_references(self):
        self.assertEqual(locate("""\
SHOVEL is between SHOVEL and A
A is at 1,2
"""), (1, 2))

    def test_conflicting_definitions(self):
        with self.assertRaisesRegex(ValueError, "Inconsistent"):
            locate("SHOVEL is at 1,2\nSHOVEL is at 1,3\n")

    def test_unresolved(self):
        with self.assertRaisesRegex(ValueError, "Could not determine"):
            locate("SHOVEL is +0,+0 from A\nA is +0,+0 from SHOVEL\n")


if __name__ == "__main__":
    unittest.main()
