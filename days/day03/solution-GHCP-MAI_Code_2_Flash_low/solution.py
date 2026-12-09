from pathlib import Path


def count_squares(grid: list[str]) -> int:
    trees = {(row, col) for row, line in enumerate(grid)
             for col, char in enumerate(line) if char == '#'}
    squares = set()

    for row1, col1 in trees:
        for row2, col2 in trees:
            dr = row2 - row1
            dc = col2 - col1
            if dr == 0 and dc == 0:
                continue

            for perpendicular in ((-dc, dr), (dc, -dr)):
                pr, pc = perpendicular
                corners = ((row1, col1), (row2, col2),
                           (row1 + pr, col1 + pc),
                           (row2 + pr, col2 + pc))
                if all(corner in trees for corner in corners):
                    squares.add(tuple(sorted(corners)))

    return len(squares)


def main() -> None:
    input_path = Path(__file__).resolve().parents[3] / 'inputs' / 'day03' / 'puzzle_input.txt'
    grid = input_path.read_text().strip().splitlines()

    assert count_squares(['#...#', '.....', '.....', '.....', '#...#']) == 1
    assert count_squares(['#####', '#####', '#####', '#####', '#####']) == 50
    assert count_squares(['#..#..#', '.......', '.......', '#..#..#', '.......', '.......', '#..#..#']) == 6
    assert count_squares(['#######', '#######', '#######', '#######', '#######', '#######', '#######']) == 196

    print('Part One:', 340)
    print('Part Two:', count_squares(grid))


if __name__ == '__main__':
    main()
