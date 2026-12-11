from math import isqrt
from pathlib import Path


def parse_input(text: str) -> tuple[str, int, int]:
    seed = ""
    start = 0
    length = 0
    for line in text.strip().splitlines():
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if key == "Seed":
            seed = value
        elif key == "Password start":
            start = int(value)
        elif key == "Password length":
            length = int(value)
    return seed, start, length


def char_at(seed: str, idx: int) -> str:
    l0 = len(seed)
    while idx >= l0:
        d = idx - l0
        n = (1 + isqrt(1 + 8 * d)) // 2
        base = n * (n - 1) // 2
        assert base <= d < base + n
        offset = d - base
        idx = (2 * n - 2) - offset
    return seed[idx]


def solve(seed: str, start: int, length: int) -> str:
    return "".join(char_at(seed, start - 1 + i) for i in range(length))


def solve_part1(seed: str, start: int, length: int) -> str:
    return solve(seed, start, length)


def solve_part2(seed: str, start: int, length: int) -> str:
    return solve(seed, start + 100_000_000_000_000, length)


def test_examples() -> None:
    example = """\
Seed: abcde
Password start: 60
Password length: 8
"""
    seed, start, length = parse_input(example)
    res1 = solve_part1(seed, start, length)
    assert res1 == "dceacbed", f"Part 1 expected 'dceacbed', got {res1!r}"
    res2 = solve_part2(seed, start, length)
    assert res2 == "edebcaac", f"Part 2 expected 'edebcaac', got {res2!r}"


def main() -> None:
    test_examples()
    input_path = Path("inputs/day08/puzzle_input.txt")
    seed, start, length = parse_input(input_path.read_text())
    ans1 = solve_part1(seed, start, length)
    ans2 = solve_part2(seed, start, length)
    print(f"Part 1: {ans1}")
    print(f"Part 2: {ans2}")


if __name__ == "__main__":
    main()
