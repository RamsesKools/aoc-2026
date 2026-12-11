import random
import unittest

from solution import parse, predecessors, run

EXAMPLE = """\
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


class TestProgram(unittest.TestCase):
    def test_example(self):
        self.assertEqual(run(parse(EXAMPLE), 2026), 3545)

    def test_instructions_and_boundaries(self):
        self.assertEqual(run(parse('acc = acc + -3\nacc = 93 - acc'), 11), 85)
        for op in ('<', '>'):
            program = parse(f'acc = acc + 10 if acc {op} 100')
            self.assertEqual(run(program, 100), 100)
        self.assertEqual(run(parse('acc = acc + 10 if acc < 100'), 90), 100)
        self.assertEqual(run(parse('acc = -5 - acc if acc > -10'), -9), 4)

    def test_reverse_example(self):
        expected = [
            412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441,
            442, 447, 448, 449, 450, 455, 456, 459, 460, 463, 464, 469,
            470, 471, 472, 477, 478, 481, 486, 489, 490, 495, 496, 497,
            498, 503, 504, 507,
        ]
        intervals = predecessors(parse(EXAMPLE), 2026)
        self.assertEqual([x for a, b in intervals for x in range(a, b + 1)], expected)

    def test_reverse_random_programs(self):
        rng = random.Random(11)
        for _ in range(500):
            instructions = []
            for _ in range(rng.randrange(1, 15)):
                value = rng.randrange(-20, 21)
                operation = rng.choice([f'acc + {value}', f'{value} - acc'])
                comparison = rng.choice(['', f' if acc < {rng.randrange(-20, 21)}',
                                         f' if acc > {rng.randrange(-20, 21)}'])
                instructions.append(f'acc = {operation}{comparison}')
            program = parse('\n'.join(instructions))
            target = rng.randrange(-30, 31)
            intervals = predecessors(program, target)
            for x in range(-100, 101):
                self.assertEqual(any(a <= x <= b for a, b in intervals),
                                 run(program, x) == target, (instructions, target, x))

    def test_bad_instruction(self):
        with self.assertRaises(ValueError):
            parse('acc = 3 + acc')


if __name__ == '__main__':
    unittest.main()
