import unittest

from solution import deduce, part1, part2

FIRST = """...#..
......
F...F.
L..7..
......
...#..""".splitlines()

LARGER = """..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........""".splitlines()


class PartOneTests(unittest.TestCase):
    def test_first_example(self):
        expected = """F-7#F7
L.....
F..JF.
L..7..
F.....
L-J#LJ""".splitlines()
        self.assertEqual(deduce(FIRST), expected)
        self.assertEqual(part1(FIRST), 290521)

    def test_tiny_example(self):
        self.assertEqual(part1(["F-7", "|#|", "L-J"]), 50104)

    def test_larger_example(self):
        expected = """F7F-.....7
|||F..|L..
..||FJL-..
...LJF-..J
L..7#L..-7
F..JF-.F7|
|F7#L..|||
|||F...JLJ
||||..---7
LJLJL----J""".splitlines()
        self.assertEqual(deduce(LARGER), expected)
        self.assertEqual(part1(LARGER), 1853455)


class PartTwoTests(unittest.TestCase):
    def test_first_example(self):
        expected = """F-7#F7
L7|FJ|
FJLJFJ
L7F7L7
FJ|L7|
L-J#LJ""".splitlines()
        self.assertEqual(deduce(FIRST, single_loop=True), expected)
        self.assertEqual(part2(FIRST), 662985)

    def test_larger_example(self):
        expected = """F7F-7F7F-7
|||FJ||L7|
||||FJL-J|
|LJLJF---J
L--7#L---7
F--JF-7F7|
|F7#L7||||
|||F7|LJLJ
|||||L---7
LJLJL----J""".splitlines()
        self.assertEqual(deduce(LARGER, single_loop=True), expected)
        self.assertEqual(part2(LARGER), 2663193)

    def test_separate_loops_are_rejected(self):
        with self.assertRaises(ValueError):
            part2(["F7F7", "LJLJ"])


if __name__ == "__main__":
    unittest.main()
