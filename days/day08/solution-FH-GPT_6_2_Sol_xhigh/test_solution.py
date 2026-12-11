import unittest

from solution import parse_input, part1, part2


EXAMPLE = "Seed: abcde\nPassword start: 60\nPassword length: 8\n"


class PasswordTests(unittest.TestCase):
    def test_part_one_example(self):
        self.assertEqual(part1(*parse_input(EXAMPLE)), "dceacbed")

    def test_part_two_example(self):
        self.assertEqual(part2(*parse_input(EXAMPLE)), "edebcaac")

    def test_within_seed(self):
        self.assertEqual(part1("abcde", 2, 3), "bcd")

    def test_crosses_append_boundaries(self):
        self.assertEqual(part1("abcde", 5, 4), "eacb")

    def test_against_direct_expansion(self):
        for seed in ("ab", "abcde", "abcdefgh"):
            with self.subTest(seed=seed):
                word = seed
                for step in range(1, 101):
                    word += word[step - 1 : 2 * step - 1][::-1]
                self.assertEqual(part1(seed, 1, len(word)), word)


if __name__ == "__main__":
    unittest.main()
