"""Day 4: find the shortest repeating instructions for each barcode."""

from pathlib import Path


INPUT = Path(__file__).resolve().parents[3] / "inputs/day04/puzzle_input.txt"


def shortest_instructions(barcode: str) -> int:
    for length in range(1, len(barcode) + 1):
        colors = [None] * length
        for index, color in enumerate(barcode):
            if color == "?":
                continue
            slot = index % length
            if colors[slot] is not None and colors[slot] != color:
                break
            colors[slot] = color
        else:
            return length
    raise ValueError("A barcode must not be empty")


def solve_part1(text: str) -> int:
    return sum(shortest_instructions(line) for line in text.splitlines() if line)


def solve_part2(text: str) -> int:
    return shortest_instructions("".join(text.split()))


if __name__ == "__main__":
    text = INPUT.read_text()
    print("Part 1:", solve_part1(text))
    print("Part 2:", solve_part2(text))
