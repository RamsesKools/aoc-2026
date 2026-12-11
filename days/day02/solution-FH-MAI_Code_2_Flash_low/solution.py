from collections import Counter
from pathlib import Path

COLORS = "roygbv"
INDEX = {color: i for i, color in enumerate(COLORS)}


def distance(position: int, target: int) -> int:
    result = (target - position) % 6
    return result if result else 6


def rearrange_travel(program: str) -> tuple[str, int]:
    """Greedily consume the instruction with the greatest next distance."""
    remaining = Counter(program.strip())
    position = INDEX["r"]
    total = 0
    rearranged = []

    for _ in range(sum(remaining.values())):
        target = max(
            (color for color in COLORS if remaining[color]),
            key=lambda color: distance(position, INDEX[color]),
        )
        remaining[target] -= 1
        rearranged.append(target)
        total += distance(position, INDEX[target])
        position = INDEX[target]

    return "".join(rearranged), total


def test_examples() -> None:
    examples = {
        "rybryb": ("rrbbyy", 32),
        "vrvbvg": ("rvvvbg", 33),
        "groovyyoyo": (None, 55),
        "roygbvroygbvroygbv": (None, 103),
    }
    for program, (expected_program, expected_total) in examples.items():
        actual_program, actual_total = rearrange_travel(program)
        assert actual_total == expected_total, (program, actual_program, actual_total)
        if expected_program is not None:
            assert actual_program == expected_program, (program, actual_program)


if __name__ == "__main__":
    test_examples()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day02" / "puzzle_input.txt"
    program = input_path.read_text().strip()
    rearranged, total = rearrange_travel(program)
    print(total)
