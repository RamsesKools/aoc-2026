from collections import Counter
from pathlib import Path


COLORS = "roygbv"
COLOR_POSITIONS = {color: position for position, color in enumerate(COLORS)}


def total_distance(program: str) -> int:
    position = 0
    distance = 0
    for color in program:
        next_position = COLOR_POSITIONS[color]
        distance += (next_position - position) % len(COLORS) or len(COLORS)
        position = next_position
    return distance


def rearrange_program(program: str) -> str:
    counts = Counter(program)
    # Staying on the same color travels six steps, so use every instruction
    # of that color before moving backwards to the next available color.
    order = COLORS[0] + COLORS[:0:-1]
    return "".join(color * counts[color] for color in order)


def main() -> None:
    root = Path(__file__).resolve().parents[3]
    input_path = root / "inputs" / "day02" / "puzzle_input.txt"
    program = "".join(input_path.read_text().split())
    print(f"Part 1: {total_distance(program)}")
    print(f"Part 2: {total_distance(rearrange_program(program))}")


if __name__ == "__main__":
    main()
