from collections import Counter
from pathlib import Path

# The waypoints repeat this six-colour pattern, starting with red at index 0.
PATTERN = "roygbv"
INPUT_PATH = Path(__file__).resolve().parents[3] / "inputs" / "day02" / "puzzle_input.txt"


def distance_to(position: int, colour: str) -> int:
    """Distance from `position` to the next waypoint of `colour`, strictly ahead (1-6)."""
    return next(
        d for d in range(1, len(PATTERN) + 1)
        if PATTERN[(position + d) % len(PATTERN)] == colour
    )


def distance_travelled(program: str) -> int:
    """Part One: total distance the robot travels, starting at a red waypoint (index 0)."""
    position = 0
    total = 0
    for instruction in program:
        # Each colour appears once per cycle of six, so the next waypoint of
        # that colour is between 1 and 6 steps ahead (strictly ahead).
        step = distance_to(position, instruction)
        position += step
        total += step
    return total


def best_distance_travelled(program: str) -> int:
    """Part Two: rearrange the instructions so each step moves the robot as far as possible."""
    remaining = Counter(program)
    position = 0
    total = 0
    for _ in range(len(program)):
        # Pick the remaining colour that gives the largest distance from here.
        # Each colour has a different distance from a given position, so there are no ties
        # between different colours.
        colour = max(
            (c for c, n in remaining.items() if n > 0),
            key=lambda c: distance_to(position, c),
        )
        remaining[colour] -= 1
        step = distance_to(position, colour)
        position += step
        total += step
    return total


def main() -> None:
    # Part One examples from the puzzle text.
    assert distance_travelled("obbvb") == 16
    assert distance_travelled("roygbv") == 11
    assert distance_travelled("vbgyor") == 30
    assert distance_travelled("vvvvvv") == 35

    # Part Two examples from the puzzle text.
    assert best_distance_travelled("rybryb") == 32
    assert best_distance_travelled("vrvbvg") == 33
    assert best_distance_travelled("groovyyoyo") == 55
    assert best_distance_travelled("roygbvroygbvroygbv") == 103

    program = INPUT_PATH.read_text().strip()
    print("Part One:", distance_travelled(program))
    print("Part Two:", best_distance_travelled(program))


if __name__ == "__main__":
    main()
