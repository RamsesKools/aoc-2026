from collections import Counter
from pathlib import Path

WAYPOINTS = "roygbv"
INPUT = Path(__file__).resolve().parents[3] / "inputs/day02/puzzle_input.txt"


def part1(program: str) -> int:
    current = WAYPOINTS.index("r")
    distance = 0
    for color in program:
        target = WAYPOINTS.index(color)
        # The next waypoint is strictly ahead, even when the color is unchanged.
        distance += (target - current) % len(WAYPOINTS) or len(WAYPOINTS)
        current = target
    return distance


def rearrange(program: str) -> str:
    counts = Counter(program)
    # Staying on the current color moves the furthest, so exhaust it first.
    # After that, the preceding colors are next best, in reverse cycle order.
    order = WAYPOINTS[0] + WAYPOINTS[:0:-1]
    return "".join(color * counts[color] for color in order)


def part2(program: str) -> int:
    return part1(rearrange(program))


if __name__ == "__main__":
    program = INPUT.read_text().strip()
    print(f"Part 1: {part1(program)}")
    print(f"Part 2: {part2(program)}")
