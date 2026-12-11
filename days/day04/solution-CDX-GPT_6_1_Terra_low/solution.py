from pathlib import Path
import sys


def minimum_instructions(barcode: str) -> int:
    for period in range(1, len(barcode) + 1):
        colors = [None] * period
        for index, color in enumerate(barcode):
            if color == "?":
                continue
            slot = index % period
            if colors[slot] is not None and colors[slot] != color:
                break
            colors[slot] = color
        else:
            return period
    raise ValueError("barcode must not be empty")


def solve(text: str) -> int:
    return sum(minimum_instructions(line) for line in text.splitlines() if line)


def solve_part_two(text: str) -> int:
    return minimum_instructions("".join(text.split()))


if __name__ == "__main__":
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("inputs/day04/puzzle_input.txt")
    text = input_path.read_text()
    print(f"Part 1: {solve(text)}")
    print(f"Part 2: {solve_part_two(text)}")
