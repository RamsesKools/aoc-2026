import unittest

from solution import complete_circuit, print_time, repair


class Examples(unittest.TestCase):
    def test_first_board(self):
        board = """\
...#..
......
F...F.
L..7..
......
...#.."""
        expected = """\
F-7#F7
L.....
F..JF.
L..7..
F.....
L-J#LJ"""
        result = repair(board)
        self.assertEqual("\n".join(result), expected)
        self.assertEqual(print_time(result), 290521)

    def test_complete_board(self):
        result = repair("F-7\n|#|\nL-J")
        self.assertEqual(result, ["F-7", "|#|", "L-J"])
        self.assertEqual(print_time(result), 50104)

    def test_larger_board(self):
        board = """\
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
.........."""
        expected = """\
F7F-.....7
|||F..|L..
..||FJL-..
...LJF-..J
L..7#L..-7
F..JF-.F7|
|F7#L..|||
|||F...JLJ
||||..---7
LJLJL----J"""
        result = repair(board)
        self.assertEqual("\n".join(result), expected)
        self.assertEqual(print_time(result), 1853455)

    def test_single_circuit_first_board(self):
        board = """\
F-7#F7
L.....
F..JF.
L..7..
F.....
L-J#LJ"""
        expected = """\
F-7#F7
L7|FJ|
FJLJFJ
L7F7L7
FJ|L7|
L-J#LJ"""
        result = complete_circuit(board.splitlines())
        self.assertEqual("\n".join(result), expected)
        self.assertEqual(print_time(result), 662985)

    def test_single_circuit_larger_board(self):
        board = """\
F7F-.....7
|||F..|L..
..||FJL-..
...LJF-..J
L..7#L..-7
F..JF-.F7|
|F7#L..|||
|||F...JLJ
||||..---7
LJLJL----J"""
        expected = """\
F7F-7F7F-7
|||FJ||L7|
||||FJL-J|
|LJLJF---J
L--7#L---7
F--JF-7F7|
|F7#L7||||
|||F7|LJLJ
|||||L---7
LJLJL----J"""
        result = complete_circuit(board.splitlines())
        self.assertEqual("\n".join(result), expected)
        self.assertEqual(print_time(result), 2663193)


if __name__ == "__main__":
    unittest.main()
