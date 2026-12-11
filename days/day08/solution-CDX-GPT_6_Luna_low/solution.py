from pathlib import Path
from math import isqrt
import re


def character_at(seed: str, position: int) -> str:
    """Return a 1-indexed character without constructing the enormous string."""
    while position > len(seed):
        triangular = position - len(seed)
        step = (isqrt(1 + 8 * triangular) - 1) // 2
        if step * (step + 1) // 2 < triangular:
            step += 1

        previous_length = len(seed) + (step - 1) * step // 2
        offset = position - previous_length - 1
        # The appended block is a reversed copy of positions step..2*step-1.
        position = 2 * step - 1 - offset
    return seed[position - 1]


def generate_password(seed: str, start: int, length: int) -> str:
    return "".join(character_at(seed, position) for position in range(start, start + length))


def main() -> None:
    input_path = Path(__file__).resolve().parents[3] / "inputs/day08/puzzle_input.txt"
    text = input_path.read_text()
    seed = re.search(r"Seed: (\w+)", text).group(1)
    start = int(re.search(r"Password start: (\d+)", text).group(1))
    length = int(re.search(r"Password length: (\d+)", text).group(1))
    print(generate_password(seed, start + 100_000_000_000_000, length))


assert generate_password("abcde", 100_000_000_000_060, 8) == "edebcaac"


if __name__ == "__main__":
    main()
