from __future__ import annotations

import sys
from pathlib import Path


def parse_grid(text: str) -> list[str]:
    return [line.strip() for line in text.splitlines() if line.strip()]


def _build_row_masks(grid: list[str]) -> list[int]:
    row_masks: list[int] = []
    for row in grid:
        mask = 0
        for c, ch in enumerate(row):
            if ch == "#":
                mask |= 1 << c
        row_masks.append(mask)
    return row_masks


def solve_part1(grid: list[str]) -> int:
    if not grid:
        return 0
    num_rows = len(grid)
    num_cols = len(grid[0])
    row_masks = _build_row_masks(grid)

    total = 0
    for r in range(num_rows):
        m1 = row_masks[r]
        if not m1:
            continue
        max_d = min(num_rows - 1 - r, num_cols - 1)
        for d in range(1, max_d + 1):
            common = m1 & row_masks[r + d]
            if common:
                total += (common & (common >> d)).bit_count()
    return total


def solve_part2(grid: list[str]) -> int:
    if not grid:
        return 0
    num_rows = len(grid)
    num_cols = len(grid[0])
    row_masks = _build_row_masks(grid)

    total = 0
    for r in range(num_rows - 1):
        m0 = row_masks[r]
        if not m0:
            continue
        max_a = min(num_rows - 2 - r, num_cols - 2)
        for a in range(max_a + 1):
            ma = row_masks[r + a]
            if not ma:
                continue
            max_b = min(num_rows - 1 - r - a, num_cols - 1 - a)
            for b in range(1, max_b + 1):
                common = m0 & (ma >> b)
                if not common:
                    continue
                common &= row_masks[r + b] << a
                if not common:
                    continue
                m2_row = row_masks[r + a + b]
                m2 = (m2_row >> (b - a)) if b >= a else (m2_row << (a - b))
                common &= m2
                if common:
                    total += common.bit_count()
    return total


def main() -> None:
    default_input = (
        Path(__file__).resolve().parents[3] / "inputs" / "day03" / "puzzle_input.txt"
    )
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else default_input
    grid = parse_grid(input_path.read_text(encoding="utf-8"))
    print(f"Part 1: {solve_part1(grid)}")
    print(f"Part 2: {solve_part2(grid)}")


if __name__ == "__main__":
    main()
