"""Count squares whose four corners are trees."""

import argparse
from pathlib import Path


DEFAULT_INPUT = Path(__file__).resolve().parents[3] / "inputs/day03/puzzle_input.txt"


def parse_map(text: str) -> tuple[list[int], int]:
    rows = text.splitlines()
    if not rows or not rows[0]:
        raise ValueError("The map must not be empty")
    width = len(rows[0])
    if any(len(row) != width or set(row) - {"#", "."} for row in rows):
        raise ValueError("The map must be rectangular and contain only # and .")
    return [sum(1 << x for x, cell in enumerate(row) if cell == "#") for row in rows], width


def count_squares(text: str) -> int:
    rows, width = parse_map(text)
    total = 0
    for top in range(len(rows)):
        for bottom in range(top + 1, min(len(rows), top + width)):
            side = bottom - top
            common = rows[top] & rows[bottom]
            total += (common & (common >> side)).bit_count()
    return total


def count_all_squares(text: str) -> int:
    rows, width = parse_map(text)
    total = 0
    # Bounding box side is dx + dy. The four corners, relative to its
    # top-left, are (dy, 0), (dx+dy, dy), (0, dx), (dx, dx+dy).
    # dx > 0 and dy >= 0 give every square exactly once, including aligned ones.
    for size in range(1, min(width, len(rows))):
        for dx in range(1, size + 1):
            dy = size - dx
            for top in range(len(rows) - size):
                corners = (
                    (rows[top] >> dy)
                    & (rows[top + dy] >> size)
                    & rows[top + dx]
                    & (rows[top + size] >> dx)
                )
                total += corners.bit_count()
    return total


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", type=Path, default=DEFAULT_INPUT)
    args = parser.parse_args()
    text = args.input.read_text()
    print(f"Part 1: {count_squares(text)}")
    print(f"Part 2: {count_all_squares(text)}")


if __name__ == "__main__":
    main()
