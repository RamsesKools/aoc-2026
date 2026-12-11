from pathlib import Path
import sys


def parse_map(lines: list[str]) -> list[str]:
    rows = [line.strip() for line in lines if line.strip()]
    if not rows:
        return []

    width = len(rows[0])
    if any(len(row) != width for row in rows):
        raise ValueError("map rows must all have the same width")
    if any(cell not in ".#" for row in rows for cell in row):
        raise ValueError("map may contain only '.' and '#'")
    return rows


def count_grid_aligned_squares(lines: list[str]) -> int:
    """Count squares with horizontal and vertical sides."""
    rows = parse_map(lines)
    if not rows:
        return 0

    masks = [
        sum(1 << c for c, cell in enumerate(row) if cell == "#")
        for row in rows
    ]

    total = 0
    for top in range(len(rows)):
        for bottom in range(top + 1, len(rows)):
            side = bottom - top
            common = masks[top] & masks[bottom]
            total += (common & (common >> side)).bit_count()
    return total


def count_all_squares(lines: list[str]) -> int:
    """Count squares at any rotation whose four vertices are trees."""
    rows = parse_map(lines)
    points = [
        (x, y)
        for y, row in enumerate(rows)
        for x, cell in enumerate(row)
        if cell == "#"
    ]
    point_set = set(points)
    total = 0

    # Each square has two diagonal pairs. Keep the one whose endpoint
    # coordinates satisfy dx > 0 and dy >= 0 (horizontal when dy == 0).
    for i, (x1, y1) in enumerate(points):
        for x2, y2 in points[i + 1 :]:
            dx, dy = x2 - x1, y2 - y1
            if dx <= 0 or dy < 0:
                continue

            # Rotate half the diagonal vector by 90 degrees to find the
            # other two vertices. They must land on integer grid positions.
            qx_num = x1 + x2 - dy
            qy_num = y1 + y2 + dx
            if qx_num % 2 or qy_num % 2:
                continue
            q = (qx_num // 2, qy_num // 2)
            s = (x1 + x2 - q[0], y1 + y2 - q[1])
            if q in point_set and s in point_set:
                total += 1
    return total


def main() -> None:
    default_input = Path(__file__).resolve().parents[3] / "inputs/day03/puzzle_input.txt"
    part = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    input_path = Path(sys.argv[2]) if len(sys.argv) > 2 else default_input
    lines = input_path.read_text().splitlines()
    if part == 1:
        answer = count_grid_aligned_squares(lines)
    elif part == 2:
        answer = count_all_squares(lines)
    else:
        raise SystemExit("part must be 1 or 2")
    print(answer)


if __name__ == "__main__":
    main()
