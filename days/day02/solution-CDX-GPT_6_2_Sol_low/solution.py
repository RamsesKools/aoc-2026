from collections import Counter
from pathlib import Path

COLORS = "roygbv"


def distance(program: str) -> int:
    current = 0
    total = 0
    for color in program:
        target = COLORS.index(color)
        total += (target - current) % len(COLORS) or len(COLORS)
        current = target
    return total


def rearrange(program: str) -> str:
    counts = Counter(program)
    # Farthest first from red: red, then one step backward at a time.
    # Once a color is reached, its remaining copies all move a full lap.
    return "".join(color * counts[color] for color in COLORS[0] + COLORS[:0:-1])


if __name__ == "__main__":
    program = Path("inputs/day02/puzzle_input.txt").read_text().strip()
    print(distance(program))
    print(distance(rearrange(program)))
