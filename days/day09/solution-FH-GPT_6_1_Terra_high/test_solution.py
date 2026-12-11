import unittest
from solution import repair, solve


class Examples(unittest.TestCase):
    def test_first_example(self):
        text = """...#..
......
F...F.
L..7..
......
...#.."""
        expected = """F-7#F7
L.....
F..JF.
L..7..
F.....
L-J#LJ"""
        self.assertEqual("\n".join(repair(text)), expected)
        self.assertEqual(solve(text), 290521)

    def test_complete_board(self):
        self.assertEqual(solve("F-7\n|#|\nL-J"), 50104)

    def test_larger_example(self):
        text = """..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
.........."""
        expected = """F7F-.....7
|||F..|L..
..||FJL-..
...LJF-..J
L..7#L..-7
F..JF-.F7|
|F7#L..|||
|||F...JLJ
||||..---7
LJLJL----J"""
        self.assertEqual("\n".join(repair(text)), expected)
        self.assertEqual(solve(text), 1853455)


class LoopExamples(unittest.TestCase):
    def test_first_example(self):
        from solution import repair_loop, print_time
        text = """...#..
......
F...F.
L..7..
......
...#.."""
        expected = """F-7#F7
L7|FJ|
FJLJFJ
L7F7L7
FJ|L7|
L-J#LJ"""
        result = repair_loop(text)
        self.assertEqual("\n".join(result), expected)
        self.assertEqual(print_time(result), 662985)
        validate_loop(self, text, result)

    def test_larger_example(self):
        from solution import repair_loop, print_time
        text = """..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
.........."""
        expected = """F7F-7F7F-7
|||FJ||L7|
||||FJL-J|
|LJLJF---J
L--7#L---7
F--JF-7F7|
|F7#L7||||
|||F7|LJLJ
|||||L---7
LJLJL----J"""
        result = repair_loop(text)
        self.assertEqual("\n".join(result), expected)
        self.assertEqual(print_time(result), 2663193)
        validate_loop(self, text, result)

    def test_input_circuit(self):
        from pathlib import Path
        from solution import repair_loop
        path = Path(__file__).resolve().parents[3] / 'inputs/day09/puzzle_input.txt'
        text = path.read_text()
        validate_loop(self, text, repair_loop(text))


def validate_loop(test, text, result):
    """Independently walk every connection and check the clues and single loop."""
    directions = {'|': ((-1, 0), (1, 0)), '-': ((0, -1), (0, 1)),
                  'F': ((1, 0), (0, 1)), '7': ((1, 0), (0, -1)),
                  'L': ((-1, 0), (0, 1)), 'J': ((-1, 0), (0, -1))}
    original = text.strip().splitlines()
    height, width = len(result), len(result[0])
    graph = {}
    for r, row in enumerate(result):
        for c, tile in enumerate(row):
            test.assertTrue(original[r][c] == '.' or original[r][c] == tile)
            if tile == '#':
                continue
            test.assertIn(tile, directions)
            neighbors = []
            for dr, dc in directions[tile]:
                nr, nc = r + dr, c + dc
                test.assertTrue(0 <= nr < height and 0 <= nc < width)
                test.assertIn(result[nr][nc], directions)
                test.assertIn((-dr, -dc), directions[result[nr][nc]])
                neighbors.append((nr, nc))
            graph[(r, c)] = neighbors
    start = next(iter(graph))
    seen = {start}
    stack = [start]
    while stack:
        for neighbor in graph[stack.pop()]:
            if neighbor not in seen:
                seen.add(neighbor)
                stack.append(neighbor)
    test.assertEqual(len(seen), len(graph))


if __name__ == "__main__":
    unittest.main()
