from collections import Counter
from pathlib import Path


COLORS = "roygbv"
INPUT_PATH = Path(__file__).resolve().parents[3] / "inputs/day02/puzzle_input.txt"


def part1(program: str) -> int:
    distance = 0
    current = 0  # Red.
    for color in program:
        target = COLORS.index(color)
        steps = (target - current) % len(COLORS)
        distance += steps or len(COLORS)
        current = target
    return distance


def part2(program: str) -> int:
    counts = Counter(program)
    cycle = len(COLORS)
    distance = 0
    previous_offset = 0
    # Exhaust each color, then use the closest remaining color behind it.
    for offset in range(cycle):
        count = counts[COLORS[-offset]]
        if count:
            # Repeats take a full cycle; the first move is shorter by the gap.
            distance += count * cycle - (offset - previous_offset)
            previous_offset = offset
    return distance


if __name__ == "__main__":
    program = INPUT_PATH.read_text().strip()
    print(part1(program))
    print(part2(program))
