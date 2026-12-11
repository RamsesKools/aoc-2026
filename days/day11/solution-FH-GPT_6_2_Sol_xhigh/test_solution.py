import random
import unittest

from solution import Instruction, count_locations, parse_program, run


PART_ONE_EXAMPLE = """\
acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359
"""


class RunTests(unittest.TestCase):
    def test_part_one_example(self):
        self.assertEqual(run(parse_program(PART_ONE_EXAMPLE), 2026), 3545)

    def test_strict_less_than(self):
        program = parse_program("acc = acc + 10 if acc < 100")
        self.assertEqual(run(program, 90), 100)
        self.assertEqual(run(program, 100), 100)

    def test_strict_greater_than(self):
        program = parse_program("acc = -4 - acc if acc > -1")
        self.assertEqual(run(program, -1), -1)
        self.assertEqual(run(program, 0), -4)


class CountTests(unittest.TestCase):
    def test_part_two_example(self):
        self.assertEqual(count_locations(parse_program(PART_ONE_EXAMPLE), 2026), 40)

    def test_conditional_reflection(self):
        program = parse_program("acc = 0 - acc if acc > 0")
        self.assertEqual(count_locations(program, -7), 2)
        self.assertEqual(count_locations(program, 0), 1)
        self.assertEqual(count_locations(program, 1), 0)

    def test_large_count(self):
        program = parse_program("\n".join(
            f"acc = acc + {-2**bit} if acc > {2**bit - 1}"
            for bit in reversed(range(80))
        ))
        self.assertEqual(count_locations(program, 0), 2**80)

    def test_against_brute_force(self):
        rng = random.Random(2026)
        for _ in range(100):
            program = [
                Instruction(
                    rng.choice((-1, 1)),
                    rng.randint(-7, 7),
                    rng.choice((None, ("<", rng.randint(-7, 7)), (">", rng.randint(-7, 7)))),
                )
                for _ in range(rng.randrange(12))
            ]
            # Inverting one step increases the absolute value by at most |offset|.
            distance = sum(abs(op.offset) for op in program)
            for target in range(-10, 11):
                bound = abs(target) + distance
                expected = sum(run(program, x) == target for x in range(-bound, bound + 1))
                self.assertEqual(count_locations(program, target), expected)


if __name__ == "__main__":
    unittest.main()
