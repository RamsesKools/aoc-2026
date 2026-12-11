from math import isqrt
from pathlib import Path
import sys


def letter_at(seed: str, position: int) -> str:
    """Find a zero-based position by tracing each copied letter backwards."""
    seed_length = len(seed)
    while position >= seed_length:
        offset = position - seed_length
        step = (isqrt(8 * offset + 1) - 1) // 2 + 1
        previous_length = seed_length + step * (step - 1) // 2

        # The copied block ran from step - 1 through 2 * step - 2
        # before being appended in reverse.
        position = 2 * step - 2 - (position - previous_length)

    return seed[position]


def password(seed: str, start: int, length: int) -> str:
    return "".join(letter_at(seed, position) for position in range(start - 1, start - 1 + length))


def main() -> None:
    input_path = (
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else Path(__file__).resolve().parents[3] / "inputs/day08/puzzle_input.txt"
    )
    values = dict(line.split(": ", 1) for line in input_path.read_text().splitlines())
    seed = values["Seed"]
    start = int(values["Password start"])
    length = int(values["Password length"])
    print("Part 1:", password(seed, start, length))
    print("Part 2:", password(seed, start + 100_000_000_000_000, length))


if __name__ == "__main__":
    main()
