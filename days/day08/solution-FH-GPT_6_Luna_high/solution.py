from math import isqrt
from pathlib import Path
import sys


PART_TWO_OFFSET = 100_000_000_000_000


def character_at(seed: str, index: int) -> str:
    """Return the character at a zero-based index of the infinitely extended string."""
    if index < 0:
        raise ValueError("index must be non-negative")

    seed_length = len(seed)
    while index >= seed_length:
        # Step n appends n characters, so its first source index is
        # seed_length + n*(n-1)//2. Find the step containing this index.
        offset = index - seed_length
        step = (isqrt(8 * offset + 1) + 1) // 2
        previous_length = seed_length + step * (step - 1) // 2

        # The appended part is the reverse of old indices n-1 through 2n-2.
        index = 2 * step - 2 - (index - previous_length)

    return seed[index]


def password(seed: str, start: int, length: int) -> str:
    """Get a 1-based password slice without constructing the full string."""
    return "".join(character_at(seed, position - 1) for position in range(start, start + length))


def main() -> None:
    lines = Path(sys.argv[1] if len(sys.argv) > 1 else "inputs/day08/puzzle_input.txt").read_text().splitlines()
    seed = lines[0].split(":", 1)[1].strip()
    start = int(lines[1].split(":", 1)[1])
    length = int(lines[2].split(":", 1)[1])
    print(password(seed, start + PART_TWO_OFFSET, length))


if __name__ == "__main__":
    assert password("abcde", 60, 8) == "dceacbed"
    assert password("abcde", 100_000_000_000_060, 8) == "edebcaac"

    # Compare indexed lookup to explicit generation across all small indices.
    text = "abcde"
    for step in range(1, 25):
        text += text[step - 1 : 2 * step - 1][::-1]
        for index, expected in enumerate(text):
            assert character_at("abcde", index) == expected

    main()
