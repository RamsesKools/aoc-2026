"""Advent of Code 2026 day 3: count grid-aligned squares with trees on all four corners."""

from pathlib import Path

INPUT = Path(__file__).resolve().parents[3] / "inputs" / "day03" / "puzzle_input.txt"


def parse(text: str) -> set[tuple[int, int]]:
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    return {(r, c) for r, line in enumerate(lines) for c, ch in enumerate(line) if ch == "#"}


def part1(text: str) -> int:
    trees = parse(text)
    if not trees:
        return 0
    max_r = max(r for r, _ in trees)
    max_c = max(c for _, c in trees)
    count = 0
    for r, c in trees:
        # (r, c) is the top-left corner; k is the side length.
        for k in range(1, min(max_r - r, max_c - c) + 1):
            if (r, c + k) in trees and (r + k, c) in trees and (r + k, c + k) in trees:
                count += 1
    return count


def part2(text: str) -> int:
    """Count squares at any rotation with trees on all four corners.

    A square with corners a, b, c, d (counter-clockwise) has edge vectors
    v, rot(v), -v, -rot(v), where rot(dx, dy) = (-dy, dx). Exactly one of these
    lies in the half-open quadrant dx > 0, dy >= 0, so counting only edges
    a -> b whose vector is in that quadrant counts every square exactly once.
    """
    trees = parse(text)
    pts = sorted(trees)
    count = 0
    for ar, ac in pts:
        for br, bc in pts:
            dr, dc = br - ar, bc - ac
            if not (dr > 0 and dc >= 0):
                continue
            # rotate (dr, dc) by 90 degrees: (-dc, dr)
            if (br - dc, bc + dr) in trees and (ar - dc, ac + dr) in trees:
                count += 1
    return count


def main() -> None:
    text = INPUT.read_text()
    print("Part 1:", part1(text))
    print("Part 2:", part2(text))


if __name__ == "__main__":
    main()
