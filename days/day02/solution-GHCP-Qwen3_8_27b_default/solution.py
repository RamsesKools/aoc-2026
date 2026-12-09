import pathlib
from collections import Counter

COLORS = "roygbv"


def solve(program: str) -> int:
    total = 0
    # Robot starts at a red waypoint; track only the current color index (mod 6).
    pos = 0
    for c in program:
        target = COLORS.index(c)
        dist = (target - pos) % 6
        if dist == 0:
            dist = 6  # same color: advance a full cycle
        total += dist
        pos = target
    return total


def solve2(program: str) -> int:
    # Greedily, at each step use the still-available color that moves the robot
    # furthest from its current waypoint. Distances to the six targets are all
    # distinct, so the choice is unique.
    counts = Counter(program)
    pos = 0
    total = 0
    for _ in range(len(program)):
        best_dist = -1
        best_color = 0
        for t in range(6):
            c = COLORS[t]
            if counts[c] <= 0:
                continue
            dist = (t - pos) % 6 or 6
            if dist > best_dist:
                best_dist = dist
                best_color = t
        total += best_dist
        pos = best_color
        counts[COLORS[pos]] -= 1
    return total


def main() -> None:
    here = pathlib.Path(__file__).resolve().parents[3]
    data = (here / "inputs" / "day02" / "puzzle_input.txt").read_text()
    program = "".join(data.split())
    part_one = solve(program)
    part_two = solve2(program)
    print(part_one)
    print(part_two)


if __name__ == "__main__":
    main()
