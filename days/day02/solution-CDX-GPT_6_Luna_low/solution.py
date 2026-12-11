from pathlib import Path
from collections import Counter


COLORS = "roygbv"


def travel_distance(program: str) -> int:
    position = 0
    distance = 0

    for color in program.strip():
        target = COLORS.index(color)
        step = (target - position) % len(COLORS)
        if step == 0:
            step = len(COLORS)
        distance += step
        position = target

    return distance


def rearranged_distance(program: str) -> int:
    remaining = Counter(program.strip())
    position = 0
    distance = 0

    for _ in range(sum(remaining.values())):
        for step in range(len(COLORS), 0, -1):
            target = (position + step) % len(COLORS)
            color = COLORS[target]
            if remaining[color]:
                remaining[color] -= 1
                distance += step
                position = target
                break

    return distance


def main() -> None:
    input_path = Path(__file__).parents[3] / "inputs/day02/puzzle_input.txt"
    program = input_path.read_text().strip()
    print(rearranged_distance(program))


if __name__ == "__main__":
    main()
