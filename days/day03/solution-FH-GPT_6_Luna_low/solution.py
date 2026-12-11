from pathlib import Path


def count_squares(text: str) -> int:
    rows = [line.strip() for line in text.splitlines() if line.strip()]
    trees = {(r, c) for r, row in enumerate(rows) for c, cell in enumerate(row) if cell == "#"}
    height = len(rows)
    width = max((len(row) for row in rows), default=0)

    squares: set[tuple[tuple[int, int], ...]] = set()
    for r, c in trees:
        for dr in range(-height + 1, height):
            for dc in range(-width + 1, width):
                if dr == 0 and dc == 0:
                    continue
                # The perpendicular side vector to (dr, dc).
                rr, cc = -dc, dr
                corners = ((r, c), (r + dr, c + dc), (r + rr, c + cc), (r + dr + rr, c + dc + cc))
                if all(point in trees for point in corners):
                    squares.add(tuple(sorted(corners)))
    return len(squares)


def main() -> None:
    input_path = Path(__file__).resolve().parents[3] / "inputs/day03/puzzle_input.txt"
    print(count_squares(input_path.read_text()))


if __name__ == "__main__":
    main()
