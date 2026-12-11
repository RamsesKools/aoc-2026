import unittest

from solution import part1, part2, rearrange


class ExampleTests(unittest.TestCase):
    def test_part1(self):
        for program, expected in (
            ("obbvb", 16),
            ("roygbv", 11),
            ("vbgyor", 30),
            ("vvvvvv", 35),
        ):
            with self.subTest(program=program):
                self.assertEqual(part1(program), expected)

    def test_part2(self):
        for program, expected in (
            ("rybryb", 32),
            ("vrvbvg", 33),
            ("groovyyoyo", 55),
            ("roygbvroygbvroygbv", 103),
        ):
            with self.subTest(program=program):
                self.assertEqual(part2(program), expected)

    def test_rearrange(self):
        self.assertEqual(rearrange("rybryb"), "rrbbyy")
        self.assertEqual(rearrange("vrvbvg"), "rvvvbg")


if __name__ == "__main__":
    unittest.main()
