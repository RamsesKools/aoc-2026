from math import isqrt
from pathlib import Path


INPUT = Path(__file__).resolve().parents[3] / "inputs/day08/puzzle_input.txt"
PART_TWO_OFFSET = 100_000_000_000_000


def parse(text: str) -> tuple[str, int, int]:
    fields = dict(line.split(": ", 1) for line in text.splitlines() if line)
    return fields["Seed"], int(fields["Password start"]), int(fields["Password length"])


def letter_at(seed: str, position: int) -> str:
    """Trace a one-based position back through the reversed appended slices."""
    if position < 1:
        raise ValueError("Positions are one-based")
    if len(seed) < 2 and position > len(seed) + 1:
        raise ValueError("Seed is too short to perform step 2")
    while position > len(seed):
        # The length after step n is len(seed) + n * (n + 1) // 2.
        difference = position - len(seed)
        step = (isqrt(8 * difference + 1) - 1) // 2
        if step * (step + 1) // 2 < difference:
            step += 1
        previous_length = len(seed) + step * (step - 1) // 2
        offset = position - previous_length  # one-based within the appended copy
        position = 2 * step - offset
    return seed[position - 1]


def password(seed: str, start: int, length: int) -> str:
    return "".join(letter_at(seed, position) for position in range(start, start + length))


def main() -> None:
    seed, start, length = parse(INPUT.read_text())
    print("Part 1:", password(seed, start, length))
    print("Part 2:", password(seed, start + PART_TWO_OFFSET, length))


if __name__ == "__main__":
    main()
