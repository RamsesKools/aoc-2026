import unittest

from solution import parse_buttons, part1, part2, reachable_values

EXAMPLE = "[9] [*9] [/2] [1->9] [oct] [bksp]"


class PartOneTests(unittest.TestCase):
    def test_example(self):
        expected = {
            0, 1, 2, 4, 5, 8, 9, 11, 13, 36, 40, 49, 81, 89, 99,
            119, 121, 143, 729, 819, 891, 999,
        }
        self.assertEqual(reachable_values(parse_buttons(EXAMPLE), 3), expected)
        self.assertEqual(part1(EXAMPLE), 4268)

    def test_button_rules(self):
        cases = (
            ("[3]", 0, 3),
            ("[3]", 3, 33),
            ("[*11]", 123, 1353),
            ("[/7]", 118, 16),
            ("[1->8]", 101, 808),
            ("[0->8]", 0, 8),
            ("[oct]", 173, 255),
            ("[bksp]", 26, 2),
            ("[bksp]", 2, 0),
        )
        for label, before, after in cases:
            with self.subTest(label=label, before=before):
                (button,) = parse_buttons(label)
                self.assertEqual(button(before), after)


class PartTwoTests(unittest.TestCase):
    def test_example(self):
        self.assertEqual(part2(EXAMPLE), 35332647)

    def test_overflow_leaves_display_unchanged(self):
        buttons = parse_buttons("[4096] [*2]")
        self.assertEqual(reachable_values(buttons, max_value=9999), {0, 4096, 8192})

    def test_four_digit_limit(self):
        buttons = parse_buttons("[9]")
        self.assertEqual(reachable_values(buttons, max_value=9999), {0, 9, 99, 999, 9999})


if __name__ == "__main__":
    unittest.main()
