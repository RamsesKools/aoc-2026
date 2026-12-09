from pathlib import Path

COLORS = "roygbv"
INPUT_PATH = Path(__file__).resolve().parents[3] / "inputs" / "day02" / "puzzle_input.txt"


def distance_to_next(position: int, color: str) -> int:
    """Distance from absolute position to the next waypoint of `color` (strictly ahead)."""
    target = COLORS.index(color)
    step = (target - position) % len(COLORS)
    return step if step else len(COLORS)


def total_distance(program: str) -> int:
    position = 0  # robot starts at a red waypoint (index 0)
    total = 0
    for color in program:
        d = distance_to_next(position, color)
        total += d
        position += d
    return total


def solve(text: str) -> int:
    return total_distance(text.strip())


def rearranged_distance(program: str) -> int:
    """Part Two: reorder the instructions so each step moves as far as possible.

    At each step, pick the remaining colour whose waypoint is furthest ahead.
    Distances from one position are all different, so there are no ties.
    """
    counts = {c: 0 for c in COLORS}
    for color in program:
        counts[color] += 1

    position = 0  # robot starts at a red waypoint (index 0)
    total = 0
    for _ in range(len(program)):
        best = max((c for c in COLORS if counts[c] > 0),
                   key=lambda c: distance_to_next(position, c))
        d = distance_to_next(position, best)
        counts[best] -= 1
        total += d
        position += d
    return total


def solve_part2(text: str) -> int:
    return rearranged_distance(text.strip())


def _self_test() -> None:
    assert total_distance("obbvb") == 16
    assert total_distance("roygbv") == 11
    assert total_distance("vbgyor") == 30
    assert total_distance("vvvvvv") == 35
    assert rearranged_distance("rybryb") == 32
    assert rearranged_distance("vrvbvg") == 33
    assert rearranged_distance("groovyyoyo") == 55
    assert rearranged_distance("roygbvroygbvroygbv") == 103


if __name__ == "__main__":
    _self_test()
    text = INPUT_PATH.read_text()
    print(solve(text))
    print(solve_part2(text))
