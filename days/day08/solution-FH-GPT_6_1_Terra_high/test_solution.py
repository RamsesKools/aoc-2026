import random
import unittest

from solution import letter_at, parse, password


class PasswordTests(unittest.TestCase):
    def test_puzzle_examples(self):
        seed, start, length = parse("Seed: abcde\nPassword start: 60\nPassword length: 8\n")
        self.assertEqual(password(seed, start, length), "dceacbed")
        self.assertEqual(password(seed, start + 100_000_000_000_000, length), "edebcaac")

    def test_example_steps(self):
        expected = [
            "abcde", "abcdea", "abcdeacb", "abcdeacbedc",
            "abcdeacbedccaed", "abcdeacbedccaedebcae",
            "abcdeacbedccaedebcaecdebca",
            "abcdeacbedccaedebcaecdebcaaccdebc",
            "abcdeacbedccaedebcaecdebcaaccdebcdeaccdeb",
            "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccde",
            "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccd",
            "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc",
        ]
        for text in expected:
            with self.subTest(length=len(text)):
                self.assertEqual(password("abcde", 1, len(text)), text)

    def test_against_direct_construction(self):
        rng = random.Random(42)
        for seed in ["ab", "abc", "abcde", "abcdefgh", "abcdefghijklmnop"]:
            text = seed
            for step in range(1, 501):
                text += text[step - 1:2 * step - 1][::-1]
                # Cover both ends of each appended block and arbitrary positions.
                for position in (len(text) - step + 1, len(text), rng.randint(1, len(text))):
                    self.assertEqual(letter_at(seed, position), text[position - 1])
            for _ in range(50):
                start = rng.randint(1, len(text) - 100)
                self.assertEqual(password(seed, start, 100), text[start - 1:start + 99])

    def test_start_and_end_positions(self):
        self.assertEqual(password("abcde", 1, 1), "a")
        self.assertEqual(password("abcde", 5, 3), "eac")
        self.assertEqual(password("abcde", 8, 1), "b")
        self.assertEqual(password("abcde", 9, 1), "e")


if __name__ == "__main__":
    unittest.main()
