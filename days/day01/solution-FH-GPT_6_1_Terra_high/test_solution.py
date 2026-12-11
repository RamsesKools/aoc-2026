import unittest

from solution import frequency_product, solve


EXAMPLE = """\
57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
"""


class SolveTests(unittest.TestCase):
    def test_example(self):
        self.assertEqual(solve(EXAMPLE), (186276, 193050))

    def test_three_distinct_ids_and_whitespace(self):
        self.assertEqual(solve("2  3\n2\n5\n"), (30, 30))

    def test_most_frequent_tie_at_cutoff(self):
        with self.assertRaises(ValueError):
            frequency_product("1 1 1 2 2 3 4", most=True)

    def test_least_frequent_tie_at_cutoff(self):
        with self.assertRaises(ValueError):
            frequency_product("1 2 3 3 4 4 5 5 5", most=False)

    def test_not_enough_distinct_ids(self):
        with self.assertRaises(ValueError):
            solve("1 2 1")


if __name__ == "__main__":
    unittest.main()
