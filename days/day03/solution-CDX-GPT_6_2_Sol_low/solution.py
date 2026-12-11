from pathlib import Path


def count_squares(rows):
    masks = [int(row.translate(str.maketrans(".#", "01")), 2) for row in rows]
    width = len(rows[0]) if rows else 0
    total = 0
    for top, mask in enumerate(masks):
        for side in range(1, min(width, len(masks) - top)):
            shared = mask & masks[top + side]
            total += (shared & (shared >> side)).bit_count()
    return total


def count_all_squares(rows):
    trees = {(x, y) for y, row in enumerate(rows)
             for x, cell in enumerate(row) if cell == "#"}
    width = len(rows[0]) if rows else 0
    total = 0
    for x, y in trees:
        # Use the top corner (leftmost if tied) and its rightward edge.
        # Rotating (dx, dy) gives the other edge, (-dy, dx).
        for dx in range(1, min(width - x, len(rows) - y)):
            for dy in range(min(x + 1, len(rows) - y - dx)):
                if ((x + dx, y + dy) in trees
                        and (x - dy, y + dx) in trees
                        and (x + dx - dy, y + dy + dx) in trees):
                    total += 1
    return total


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[3]
    rows = (root / "inputs/day03/puzzle_input.txt").read_text().splitlines()
    print(count_squares(rows))
    print(count_all_squares(rows))
