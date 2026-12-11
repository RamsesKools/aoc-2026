"""Examples from the puzzle text. Run: uv run python <this file>"""

import random

from solution import Instruction, count_sources, parse, part1, part2, run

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


def test_single_instructions() -> None:
    assert run(parse("acc = acc + -3\nacc = 93 - acc"), 11) == 85
    assert run(parse("acc = acc + 10 if acc < 100"), 90) == 100
    assert run(parse("acc = acc + 10 if acc < 100"), 100) == 100


def test_part1() -> None:
    assert part1(EXAMPLE) == 3545


def test_part2() -> None:
    assert part2(EXAMPLE) == 40
    sources = [x for x in range(-10_000, 10_000) if run(parse(EXAMPLE), x) == 2026]
    assert len(sources) == 40
    assert (sources[0], sources[-1]) == (412, 507)


def test_part2_against_brute_force() -> None:
    rng = random.Random(11)
    for _ in range(300):
        program = [
            Instruction(
                rng.choice((1, -1)),
                rng.randint(-30, 30),
                rng.choice((None, "<", ">")),
                rng.randint(-40, 40),
            )
            for _ in range(rng.randint(1, 15))
        ]
        # Each step moves |acc| by at most 30, so every source of t is within |t| + 450.
        finals = [run(program, x) for x in range(-500, 501)]
        for target in range(-50, 51, 7):
            assert count_sources(program, target) == finals.count(target)


if __name__ == "__main__":
    test_single_instructions()
    test_part1()
    test_part2()
    test_part2_against_brute_force()
    print("ok")
