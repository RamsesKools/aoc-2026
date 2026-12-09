from collections import Counter
from pathlib import Path

COLORS = "roygbv"


def travel_distance(program: str) -> int:
    position = 0
    total = 0

    for instruction in program:
        target = COLORS.index(instruction)
        distance = (target - position) % len(COLORS)
        if distance == 0:
            distance = len(COLORS)
        total += distance
        position = (position + distance) % len(COLORS)

    return total


def rearranged_distance(program: str) -> int:
    counts = Counter(program)
    position = 0
    total = 0

    while sum(counts.values()) > 0:
        best_distance = -1
        best_target = None

        for target, color in enumerate(COLORS):
            if counts[color] == 0:
                continue
            distance = (target - position) % len(COLORS)
            if distance == 0:
                distance = len(COLORS)
            if distance > best_distance:
                best_distance = distance
                best_target = target

        counts[COLORS[best_target]] -= 1
        total += best_distance
        position = (position + best_distance) % len(COLORS)

    return total


def solve(input_path: Path) -> tuple[int, int]:
    program = input_path.read_text().strip()
    return travel_distance(program), rearranged_distance(program)


if __name__ == "__main__":
    puzzle_input = Path("inputs/day02/puzzle_input.txt")
    part1, part2 = solve(puzzle_input)
    print(f"Part One: {part1}")
    print(f"Part Two: {part2}")
