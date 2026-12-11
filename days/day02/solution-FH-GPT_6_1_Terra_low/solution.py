from collections import Counter
from pathlib import Path


COLORS = "roygbv"


def part1(program: str) -> int:
    position = 0
    distance = 0
    for color in program.strip():
        target = COLORS.index(color)
        distance += (target - position) % 6 or 6
        position = target
    return distance


def part2(program: str) -> int:
    remaining = Counter(program.strip())
    position = 0
    distance = 0
    for _ in range(sum(remaining.values())):
        for step in range(6, 0, -1):
            target = (position + step) % 6
            color = COLORS[target]
            if remaining[color]:
                remaining[color] -= 1
                position = target
                distance += step
                break
    return distance


def main() -> None:
    program = Path("inputs/day02/puzzle_input.txt").read_text()
    print(part1(program))
    print(part2(program))


if __name__ == "__main__":
    main()
