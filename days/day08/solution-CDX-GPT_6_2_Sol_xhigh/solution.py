from math import isqrt
from pathlib import Path


PART_TWO_OFFSET = 100_000_000_000_000


def parse_input(text: str) -> tuple[str, int, int]:
    fields = dict(line.split(": ", 1) for line in text.splitlines())
    return fields["Seed"], int(fields["Password start"]), int(fields["Password length"])


def letter_at(seed: str, position: int) -> str:
    seed_length = len(seed)
    while position > seed_length:
        # Invert the triangular count of letters appended before this step.
        extra_index = position - seed_length - 1
        step = (isqrt(8 * extra_index + 1) + 1) // 2
        before = seed_length + step * (step - 1) // 2

        # The new block starts with source position 2 * step - 1 and runs backward.
        position = 2 * step - (position - before)
    return seed[position - 1]


def password(seed: str, start: int, length: int) -> str:
    return "".join(letter_at(seed, position) for position in range(start, start + length))


if __name__ == "__main__":
    input_path = Path(__file__).resolve().parents[3] / "inputs/day08/puzzle_input.txt"
    seed, start, length = parse_input(input_path.read_text())
    print(password(seed, start, length))
    print(password(seed, start + PART_TWO_OFFSET, length))
