from math import isqrt
from pathlib import Path


INPUT = Path(__file__).resolve().parents[3] / "inputs/day08/puzzle_input.txt"
PART_TWO_OFFSET = 100_000_000_000_000


def parse_input(text: str) -> tuple[str, int, int]:
    fields = dict(line.split(": ", 1) for line in text.splitlines())
    return fields["Seed"], int(fields["Password start"]), int(fields["Password length"])


def letter_at(seed: str, index: int) -> str:
    """Find the letter at a zero-based index without extending the seed."""
    while index >= len(seed):
        appended_index = index - len(seed)
        # Step n starts after 1 + ... + (n - 1) appended letters.
        step = (isqrt(8 * appended_index + 1) + 1) // 2
        offset = appended_index - step * (step - 1) // 2
        # The reversed copy reads source indices 2*n - 2 down to n - 1.
        index = 2 * step - 2 - offset
    return seed[index]


def password(seed: str, start: int, length: int) -> str:
    begin = start - 1
    return "".join(letter_at(seed, i) for i in range(begin, begin + length))


def part1(seed: str, start: int, length: int) -> str:
    return password(seed, start, length)


def part2(seed: str, start: int, length: int) -> str:
    return password(seed, start + PART_TWO_OFFSET, length)


def main() -> None:
    params = parse_input(INPUT.read_text())
    print(part1(*params))
    print(part2(*params))


if __name__ == "__main__":
    main()
