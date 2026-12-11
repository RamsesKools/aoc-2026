from collections import Counter
from pathlib import Path


COLORS = "roygbv"


def distance(program: str) -> int:
    position = 0
    total = 0
    for color in program.strip():
        target = COLORS.index(color)
        total += (target - position) % len(COLORS) or len(COLORS)
        position = target
    return total


def rearranged_distance(program: str) -> int:
    remaining = Counter(program.strip())
    position = 0
    total = 0
    while remaining:
        for step in range(len(COLORS), 0, -1):
            target = (position + step) % len(COLORS)
            color = COLORS[target]
            if remaining[color]:
                total += step
                position = target
                remaining[color] -= 1
                if not remaining[color]:
                    del remaining[color]
                break
    return total


def main() -> None:
    program = Path("inputs/day02/puzzle_input.txt").read_text()
    print(f"Part 1: {distance(program)}")
    print(f"Part 2: {rearranged_distance(program)}")


if __name__ == "__main__":
    main()
