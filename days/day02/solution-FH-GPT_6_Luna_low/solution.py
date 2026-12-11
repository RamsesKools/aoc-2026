from collections import Counter
from pathlib import Path

COLORS = "roygbv"


def travel_distance(program: str) -> int:
    remaining = Counter(program.strip())
    position = 0
    distance = 0

    while remaining:
        best_color = None
        best_steps = -1
        for color in COLORS:
            if remaining[color]:
                steps = (COLORS.index(color) - position) % len(COLORS)
                if steps == 0:
                    steps = len(COLORS)
                if steps > best_steps:
                    best_color, best_steps = color, steps
        distance += best_steps
        position = COLORS.index(best_color)
        remaining[best_color] -= 1
        if not remaining[best_color]:
            del remaining[best_color]

    return distance


def main() -> None:
    input_path = Path(__file__).resolve().parents[3] / "inputs/day02/puzzle_input.txt"
    program = input_path.read_text().strip()
    print(travel_distance(program))


if __name__ == "__main__":
    assert travel_distance("rybryb") == 32
    assert travel_distance("vrvbvg") == 33
    assert travel_distance("groovyyoyo") == 55
    assert travel_distance("roygbvroygbvroygbv") == 103
    main()
