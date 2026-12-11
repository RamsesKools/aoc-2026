from collections import Counter
from pathlib import Path

COLORS = "roygbv"


def travel_distance(program: str) -> int:
    position = 0
    distance = 0
    for color in program.strip():
        target = COLORS.index(color)
        steps = (target - position % len(COLORS)) % len(COLORS)
        if steps == 0:
            steps = len(COLORS)
        position += steps
        distance += steps
    return distance


def best_travel_distance(program: str) -> int:
    remaining = Counter(program.strip())
    position = 0
    distance = 0

    while any(remaining.values()):
        best_color = None
        best_steps = -1
        for color, count in remaining.items():
            if count == 0:
                continue
            target = COLORS.index(color)
            steps = (target - position % len(COLORS)) % len(COLORS)
            if steps == 0:
                steps = len(COLORS)
            if steps > best_steps:
                best_color = color
                best_steps = steps

        remaining[best_color] -= 1
        position += best_steps
        distance += best_steps

    return distance


def main() -> None:
    program = Path("inputs/day02/puzzle_input.txt").read_text().strip()
    print(best_travel_distance(program))


if __name__ == "__main__":
    assert travel_distance("obbvb") == 16
    assert travel_distance("roygbv") == 11
    assert travel_distance("vbgyor") == 30
    assert travel_distance("vvvvvv") == 35
    assert best_travel_distance("rybryb") == 32
    assert best_travel_distance("vrvbvg") == 33
    assert best_travel_distance("groovyyoyo") == 55
    assert best_travel_distance("roygbvroygbvroygbv") == 103
    main()
