from pathlib import Path


def solve_part1(text: str) -> int:
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    if not lines:
        return 0
    rows = len(lines)
    cols = len(lines[0])
    max_side = min(rows, cols) - 1

    # Represent each row as a bitmask where bit c is 1 if lines[r][c] == '#'
    row_masks = []
    for line in lines:
        mask = 0
        for c, ch in enumerate(line):
            if ch == "#":
                mask |= 1 << c
        row_masks.append(mask)

    count = 0
    for d in range(1, max_side + 1):
        for r in range(rows - d):
            common = row_masks[r] & row_masks[r + d]
            pairs = common & (common >> d)
            count += pairs.bit_count()
    return count


def solve_part2(text: str) -> int:
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    if not lines:
        return 0
    rows = len(lines)
    cols = len(lines[0])

    # Every unique square in the grid has a unique bounding box and orientation vector (dr, dc)
    # where dr >= 0 and dc > 0.
    # For a top-most (or top-left if dr == 0) corner (r, c), the four corners are:
    # A = (r, c)
    # B = (r + dr, c + dc)
    # C = (r + dc, c - dr)
    # D = (r + dr + dc, c + dc - dr)
    # Using row bitmasks: for a fixed r, dr, dc:
    # A at col c in row r
    # B at col c + dc in row r + dr  => shift right by dc aligns with c
    # C at col c - dr in row r + dc  => shift left by dr aligns with c
    # D at col c + dc - dr in row r + dr + dc => shift right by (dc - dr) aligns with c
    row_masks = []
    for line in lines:
        mask = 0
        for c, ch in enumerate(line):
            if ch == "#":
                mask |= 1 << c
        row_masks.append(mask)

    count = 0
    max_span = min(rows, cols) - 1
    for dr in range(0, max_span + 1):
        for dc in range(1, max_span + 1 - dr):
            span = dr + dc
            shift_d = dc - dr
            for r in range(rows - span):
                m_a = row_masks[r]
                m_b = row_masks[r + dr] >> dc
                m_c = row_masks[r + dc] << dr
                if shift_d >= 0:
                    m_d = row_masks[r + span] >> shift_d
                else:
                    m_d = row_masks[r + span] << (-shift_d)
                common = m_a & m_b & m_c & m_d
                count += common.bit_count()
    return count


def run_tests() -> None:
    examples_1 = [
        """
#...#
.....
.....
.....
#...#
""",
        """
.#..#
.....
.....
.#..#
.....
""",
        """
.....
.....
.##..
.##..
.....
""",
        """
#.###
.##.#
##.##
.#.#.
.##.#
""",
    ]
    for ex in examples_1:
        assert solve_part1(ex) == 1, f"Failed on {ex}"

    examples_2 = [
        """
#..#
.##.
.##.
#..#
""",
        """
#...#
.....
..#.#
.....
#.#.#
""",
        """
#...#..
.......
..#...#
.......
#...#..
.......
..#...#
""",
        """
.##..
.##.#
.....
#.##.
..##.
""",
    ]
    for ex in examples_2:
        assert solve_part1(ex) == 2, f"Failed on {ex}"

    ex_5 = """
#.#.#
.....
#.#.#
.....
#.#.#
"""
    assert solve_part1(ex_5) == 5

    ex_30 = """
#####
#####
#####
#####
#####
"""
    assert solve_part1(ex_30) == 30

    p2_ex_1 = [
        """
#...#
.....
.....
.....
#...#
""",
        """
.#...
....#
.....
#....
...#.
""",
        """
..#..
.....
#...#
.....
..#..
""",
        """
....#..
.......
#......
.......
......#
.......
..#....
""",
    ]
    for ex in p2_ex_1:
        assert solve_part2(ex) == 1, f"Failed p2 on {ex}"

    p2_ex_6 = [
        """
#..#..#
.......
.......
#..#..#
.......
.......
#..#..#
""",
        """
..#....
....#..
.#....#
...#...
#....#.
..#....
....#..
""",
    ]
    for ex in p2_ex_6:
        assert solve_part2(ex) == 6, f"Failed p2 on {ex}"

    p2_ex_5 = """
#.###
.##.#
##.##
.#.#.
.##.#
"""
    assert solve_part2(p2_ex_5) == 5

    p2_ex_196 = """
#######
#######
#######
#######
#######
#######
#######
"""
    assert solve_part2(p2_ex_196) == 196


if __name__ == "__main__":
    run_tests()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day03" / "puzzle_input.txt"
    puzzle_input = input_path.read_text()
    print(f"Part 1: {solve_part1(puzzle_input)}")
    print(f"Part 2: {solve_part2(puzzle_input)}")
