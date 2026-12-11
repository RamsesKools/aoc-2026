from pathlib import Path
import argparse


def parse_grid(text: str) -> list[str]:
    rows = text.splitlines()
    if not rows:
        return rows

    width = len(rows[0])
    if any(len(row) != width or set(row) - {".", "#"} for row in rows):
        raise ValueError("Expected a rectangular grid of '.' and '#' characters")
    return rows


def count_squares(text: str) -> int:
    rows = parse_grid(text)
    if not rows:
        return 0

    masks = [
        sum(1 << column for column, cell in enumerate(row) if cell == "#")
        for row in rows
    ]
    total = 0
    for side in range(1, min(len(rows), len(rows[0]))):
        for top in range(len(rows) - side):
            corners = masks[top] & masks[top + side]
            total += (corners & (corners >> side)).bit_count()
    return total


def count_rotated_squares(text: str) -> int:
    rows = parse_grid(text)
    trees = {
        (x, y)
        for y, row in enumerate(rows)
        for x, cell in enumerate(row)
        if cell == "#"
    }

    total = 0
    for x, y in trees:
        for right_x, right_y in trees:
            dx = right_x - x
            dy = right_y - y
            if dx <= 0 or dy < 0:
                continue

            # The other edge rotates (dx, dy) 90 degrees clockwise. The
            # starting point is the unique topmost corner, or the top-left
            # corner when the square is grid-aligned.
            if (x - dy, y + dx) in trees and (right_x - dy, right_y + dx) in trees:
                total += 1
    return total


def main() -> None:
    root = Path(__file__).resolve().parents[3]
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "input",
        nargs="?",
        type=Path,
        default=root / "inputs/day03/puzzle_input.txt",
    )
    parser.add_argument("--part", choices=("1", "2", "both"), default="both")
    args = parser.parse_args()
    text = args.input.read_text()
    if args.part in ("1", "both"):
        print(f"Part 1: {count_squares(text)}")
    if args.part in ("2", "both"):
        print(f"Part 2: {count_rotated_squares(text)}")


if __name__ == "__main__":
    main()
