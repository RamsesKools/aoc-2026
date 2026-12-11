from collections import Counter
from pathlib import Path

COLORS = "roygbv"
INDEX = {color: index for index, color in enumerate(COLORS)}


def distance_to(position: int, target: str) -> int:
    step = (INDEX[target] - position) % len(COLORS)
    return len(COLORS) if step == 0 else step


def travel_distance(program: str) -> int:
    position = INDEX["r"]
    distance = 0

    for target in program:
        distance += distance_to(position, target)
        position = INDEX[target]

    return distance


def rearranged_distance(program: str) -> int:
    counts = Counter(program)
    position = INDEX["r"]
    distance = 0

    while sum(counts.values()):
        target = max(
            (color for color in COLORS if counts[color] > 0),
            key=lambda color: distance_to(position, color),
        )
        counts[target] -= 1
        distance += distance_to(position, target)
        position = INDEX[target]

    return distance


def main() -> None:
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day02" / "puzzle_input.txt"
    program = input_path.read_text().strip()
    print(rearranged_distance(program))


if __name__ == "__main__":
    main()
