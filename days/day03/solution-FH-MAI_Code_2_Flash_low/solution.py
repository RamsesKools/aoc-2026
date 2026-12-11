from pathlib import Path


def count_squares(grid: list[str]) -> int:
    """Count every square, including rotations, by choosing each pair of points as a diagonal."""
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    trees = {(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == '#'}
    squares = set()
    points = list(trees)

    for i, (r1, c1) in enumerate(points):
        for r2, c2 in points[i + 1:]:
            dr = r2 - r1
            dc = c2 - c1

            # The differences must have the same parity for integer midpoints.
            if (dr - dc) % 2:
                continue

            # Doubled coordinates avoid sign-sensitive division for negative vectors.
            mid2_r = 2 * r1 + dr
            mid2_c = 2 * c1 + dc
            other1 = ((mid2_r - dc) // 2, (mid2_c + dr) // 2)
            other2 = ((mid2_r + dc) // 2, (mid2_c - dr) // 2)
            if other1 in trees and other2 in trees:
                corners = frozenset(((r1, c1), (r2, c2), other1, other2))
                if len(corners) == 4:
                    squares.add(corners)

    return len(squares)


def solve(path: Path) -> int:
    grid = path.read_text().strip().splitlines()
    return count_squares(grid)


if __name__ == '__main__':
    part1_examples = [
        ("#...#\n.....\n.....\n.....\n#...#", 1),
        ("#..#\n.##.\n.##.\n#..#", 2),
        ("#.#.#\n.....\n#.#.#\n.....\n#.#.#", 5),
        ("#####\n#####\n#####\n#####\n#####", 30),
    ]

    part2_examples = [
        ("#...#\n.....\n.....\n.....\n#...#", 1),
        (".#...\n....#\n.....\n#....\n...#.", 1),
        ("..#..\n.....\n#...#\n.....\n..#..", 1),
        ("....#..\n.......\n#......\n.......\n......#\n.......\n..#....", 1),
        ("#..#..#\n.......\n.......\n#..#..#\n.......\n.......\n#..#..#", 6),
        ("..#....\n....#..\n.#....#\n...#...\n#....#.\n..#....\n....#..", 6),
        ("#.###\n.##.#\n##.##\n.#.#.\n.##.#", 5),
        ("#######\n#######\n#######\n#######\n#######\n#######\n#######", 196),
    ]

    for i, (text, expected) in enumerate(part2_examples, 1):
        actual = count_squares(text.splitlines())
        assert actual == expected, f'example {i}: expected {expected}, got {actual}'

    answer = solve(Path('inputs/day03/puzzle_input.txt'))
    print(answer)
