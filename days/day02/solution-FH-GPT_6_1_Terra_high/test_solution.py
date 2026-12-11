import itertools
import unittest
from collections import Counter

from solution import COLORS, rearrange_greedily, travel_distance


def simulate(program: str) -> int:
    position = 0
    for color in program:
        position += 1
        while COLORS[position % len(COLORS)] != color:
            position += 1
    return position


def check_greedy(program: str, rearranged: str) -> None:
    assert Counter(program) == Counter(rearranged)
    remaining = list(program)
    position = 0
    for color in rearranged:
        possible_distances = {}
        for candidate in set(remaining):
            target = position + 1
            while COLORS[target % len(COLORS)] != candidate:
                target += 1
            possible_distances[candidate] = target - position
        assert possible_distances[color] == max(possible_distances.values())
        position += possible_distances[color]
        remaining.remove(color)


class TravelDistanceTests(unittest.TestCase):
    def test_examples(self):
        for program, expected in (
            ("obbvb", 16),
            ("roygbv", 11),
            ("vbgyor", 30),
            ("vvvvvv", 35),
        ):
            with self.subTest(program=program):
                self.assertEqual(travel_distance(program), expected)

    def test_all_short_programs_against_simulation(self):
        for length in range(6):
            for colors in itertools.product(COLORS, repeat=length):
                program = "".join(colors)
                self.assertEqual(travel_distance(program), simulate(program), program)
                check_greedy(program, rearrange_greedily(program))

    def test_input_newline(self):
        self.assertEqual(travel_distance("obbvb\n"), 16)
        self.assertEqual(rearrange_greedily("rybryb\n"), "rrbbyy")

    def test_part_two_examples(self):
        for program, expected in (
            ("rybryb", 32),
            ("vrvbvg", 33),
            ("groovyyoyo", 55),
            ("roygbvroygbvroygbv", 103),
        ):
            with self.subTest(program=program):
                rearranged = rearrange_greedily(program)
                check_greedy(program, rearranged)
                self.assertEqual(simulate(rearranged), expected)
                self.assertEqual(travel_distance(rearranged), expected)
        self.assertEqual(rearrange_greedily("vrvbvg"), "rvvvbg")

    def test_puzzle_program_greedy(self):
        from pathlib import Path
        path = Path(__file__).resolve().parents[3] / "inputs/day02/puzzle_input.txt"
        program = path.read_text().strip()
        rearranged = rearrange_greedily(program)
        check_greedy(program, rearranged)
        self.assertEqual(travel_distance(rearranged), simulate(rearranged))


if __name__ == "__main__":
    unittest.main()
