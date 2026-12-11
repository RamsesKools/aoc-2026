from pathlib import Path
from math import isqrt
import sys


def letter_at(seed: str, position: int) -> str:
    """Return the letter at a zero-based position in the extended string."""
    seed_length = len(seed)
    while position >= seed_length:
        # Find the step whose appended block contains this position.
        distance = position - seed_length
        step = (isqrt(8 * distance + 1) + 1) // 2
        block_start = seed_length + step * (step - 1) // 2
        offset = position - block_start
        position = 2 * step - 2 - offset
    return seed[position]


def password(text: str, start_offset: int = 0) -> str:
    parameters = dict(line.split(": ", 1) for line in text.strip().splitlines())
    seed = parameters["Seed"]
    start = int(parameters["Password start"]) - 1 + start_offset
    length = int(parameters["Password length"])
    return "".join(letter_at(seed, position) for position in range(start, start + length))


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("inputs/day08/puzzle_input.txt")
    text = path.read_text()
    print(f"Part 1: {password(text)}")
    print(f"Part 2: {password(text, 100_000_000_000_000)}")
