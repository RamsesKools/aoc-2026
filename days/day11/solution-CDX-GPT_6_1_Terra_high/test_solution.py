from collections import defaultdict
from pathlib import Path
import random
import unittest

from solution import count_inputs, possible_inputs, run_program


DAY_DIR = Path(__file__).resolve().parents[1]
EXAMPLE = (DAY_DIR / "part1.md").read_text().split("```text\n", 1)[1].split("```", 1)[0]


def forward_count(text: str, target: int) -> int:
    """Count starting values by carrying multiplicities forward through the program."""
    instructions = []
    bound = abs(target)
    for line in text.splitlines():
        assignment, *condition = line.split(" if ")
        tokens = assignment.split()
        reflect = tokens[2] != "acc"
        offset = int(tokens[2] if reflect else tokens[4])
        comparison, threshold = (condition[0].split()[1:] if condition else (None, None))
        instructions.append((reflect, offset, comparison, int(threshold) if threshold else None))
        bound += abs(offset)

    # Each instruction can increase the absolute value by at most abs(offset),
    # so no starting value beyond this bound can reach the target.
    segments = [(-bound, bound, 1)]
    for reflect, offset, comparison, threshold in instructions:
        events = defaultdict(int)

        def add(low, high, weight):
            if low <= high:
                events[low] += weight
                events[high + 1] -= weight

        for low, high, weight in segments:
            if comparison == "<":
                apply_low, apply_high = low, min(high, threshold - 1)
                add(max(low, threshold), high, weight)
            elif comparison == ">":
                apply_low, apply_high = max(low, threshold + 1), high
                add(low, min(high, threshold), weight)
            else:
                apply_low, apply_high = low, high
            if apply_low <= apply_high:
                if reflect:
                    add(offset - apply_high, offset - apply_low, weight)
                else:
                    add(apply_low + offset, apply_high + offset, weight)

        segments = []
        weight = 0
        previous = None
        for position in sorted(events):
            if previous is not None and previous < position and weight:
                segments.append((previous, position - 1, weight))
            weight += events[position]
            previous = position
    return next((weight for low, high, weight in segments if low <= target <= high), 0)


class SolutionTests(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(run_program(EXAMPLE), 3545)
        expected = [
            412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441,
            442, 447, 448, 449, 450, 455, 456, 459, 460, 463, 464, 469,
            470, 471, 472, 477, 478, 481, 486, 489, 490, 495, 496, 497,
            498, 503, 504, 507,
        ]
        actual = [n for low, high in possible_inputs(EXAMPLE) for n in range(low, high + 1)]
        self.assertEqual(actual, expected)
        self.assertEqual(forward_count(EXAMPLE, 2026), 40)

    def test_random_small_programs_against_exhaustive_search(self):
        rng = random.Random(11)
        for _ in range(300):
            lines = []
            bound = 5
            for _ in range(rng.randrange(8)):
                offset = rng.randint(-5, 5)
                bound += abs(offset)
                if rng.choice((False, True)):
                    line = f"acc = acc + {offset}"
                else:
                    line = f"acc = {offset} - acc"
                condition = rng.choice(("", " < ", " > "))
                if condition:
                    line += f" if acc{condition}{rng.randint(-5, 5)}"
                lines.append(line)
            program = "\n".join(lines)
            target = rng.randint(-5, 5)
            expected = [
                value for value in range(-bound, bound + 1)
                if run_program(program, value) == target
            ]
            actual = [n for low, high in possible_inputs(program, target) for n in range(low, high + 1)]
            self.assertEqual(actual, expected, program)
            self.assertEqual(forward_count(program, target), len(expected), program)

    def test_puzzle_input_against_forward_count(self):
        input_file = DAY_DIR.parents[1] / "inputs/day11/puzzle_input.txt"
        if not input_file.exists():
            self.skipTest("Puzzle input is not available")
        text = input_file.read_text()
        self.assertEqual(count_inputs(text), forward_count(text, 2026))


if __name__ == "__main__":
    unittest.main()
