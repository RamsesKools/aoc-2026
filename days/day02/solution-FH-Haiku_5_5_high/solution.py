"""Day 2: total distance travelled by the robot.

Part 1: follow the program as written.
Part 2: rearrange the program greedily so each step moves the furthest possible.
"""

from collections import Counter
from pathlib import Path
import sys

COLORS = "roygbv"  # waypoint sequence repeats with period 6, robot starts at index 0 (red)
PERIOD = len(COLORS)
INPUT_PATH = Path(__file__).resolve().parents[3] / "inputs" / "day02" / "puzzle_input.txt"


def distance(pos: int, color: str) -> int:
    """Distance from waypoint index pos to the next waypoint of the given colour."""
    step = (COLORS.index(color) - pos) % PERIOD
    return step if step else PERIOD


def part1(program: str) -> int:
    pos = 0  # absolute index of the current waypoint (mod PERIOD is its colour)
    total = 0
    for ch in program:
        step = distance(pos, ch)
        total += step
        pos += step
    return total


def part2(program: str) -> int:
    remaining = Counter(program)
    pos = 0
    total = 0
    for _ in range(len(program)):
        # Distances for distinct colours from the same position are all distinct,
        # so the best remaining colour is unambiguous.
        best = max((c for c in remaining if remaining[c] > 0), key=lambda c: distance(pos, c))
        step = distance(pos, best)
        total += step
        pos += step
        remaining[best] -= 1
    return total


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else INPUT_PATH
    program = path.read_text().strip()
    print("Part 1:", part1(program))
    print("Part 2:", part2(program))


if __name__ == "__main__":
    main()
