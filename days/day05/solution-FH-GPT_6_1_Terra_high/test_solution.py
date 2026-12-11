import unittest

from solution import parse_buttons, press, reachable


class MicrowaveTests(unittest.TestCase):
    def test_example(self):
        buttons = parse_buttons("[9] [*9] [/2] [1->9] [oct] [bksp]")
        expected = {
            0, 1, 2, 4, 5, 8, 9, 11, 13, 36, 40, 49, 81, 89, 99,
            119, 121, 143, 729, 819, 891, 999,
        }
        self.assertEqual(reachable(buttons, 3), expected)
        self.assertEqual(sum(expected), 4268)

    def test_button_examples_and_zero(self):
        for value, button, expected in [
            (0, "3", 3), (3, "3", 33), (123, "*11", 1353),
            (118, "/7", 16), (16, "/7", 2), (101, "1->8", 808),
            (0, "0->8", 8), (123, "oct", 173), (173, "oct", 255),
            (26, "bksp", 2), (2, "bksp", 0), (0, "bksp", 0),
            (100, "1->0", 0), (0, "0", 0),
        ]:
            with self.subTest(value=value, button=button):
                self.assertEqual(press(value, button), expected)

    def test_part_two_example(self):
        buttons = parse_buttons("[9] [*9] [/2] [1->9] [oct] [bksp]")
        values = reachable(buttons, None, limit=9999)
        self.assertEqual(sum(values), 35332647)
        self.assertTrue(all(0 <= value <= 9999 for value in values))

    def test_overflow_does_not_create_new_values(self):
        self.assertEqual(reachable(["9"], None, limit=9999), {0, 9, 99, 999, 9999})
        self.assertEqual(reachable(["9", "*9"], None, limit=9), {0, 9})

    def test_at_most_not_exactly(self):
        self.assertEqual(reachable(["9"], 3), {0, 9, 99, 999})
        self.assertEqual(reachable(["9"], 0), {0})


if __name__ == "__main__":
    unittest.main()
