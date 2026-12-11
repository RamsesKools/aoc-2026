from pathlib import Path


def parse_grid(grid_text: str) -> list[str]:
    lines = [line.strip() for line in grid_text.strip().splitlines() if line.strip()]
    if lines:
        cols = len(lines[0])
        assert all(len(line) == cols for line in lines), "Non-rectangular grid"
    return lines


def count_grid_aligned_squares(grid_text: str) -> int:
    lines = parse_grid(grid_text)
    if not lines:
        return 0
    rows = len(lines)
    row_trees = [[c for c, ch in enumerate(line) if ch == "#"] for line in lines]
    row_sets = [set(cols_list) for cols_list in row_trees]

    count = 0
    for r in range(rows):
        trees = row_trees[r]
        n = len(trees)
        for i in range(n):
            c1 = trees[i]
            for j in range(i + 1, n):
                c2 = trees[j]
                r2 = r + (c2 - c1)
                if r2 >= rows:
                    break
                target_row = row_sets[r2]
                if c1 in target_row and c2 in target_row:
                    count += 1
    return count


def count_all_squares(grid_text: str) -> int:
    lines = parse_grid(grid_text)
    if not lines:
        return 0
    rows = len(lines)
    cols = len(lines[0])

    has_tree = [[ch == "#" for ch in line] for line in lines]
    trees = [(r, c) for r in range(rows) for c in range(cols) if has_tree[r][c]]

    # Every square has a unique vertex P0 = (r0, c0) and edge vector (dr, dc)
    # with dr >= 0 and dc > 0, giving vertices:
    # P0 = (r0, c0)
    # P1 = (r0 + dr, c0 + dc)
    # P2 = (r0 + dr + dc, c0 + dc - dr)
    # P3 = (r0 + dc, c0 - dr)
    # Since trees is sorted lexicographically by (r, c), any pair with r1 >= r0 and c1 > c0
    # has P1 appearing after P0 in `trees`.
    count = 0
    n = len(trees)
    for i in range(n):
        r0, c0 = trees[i]
        for j in range(i + 1, n):
            r1, c1 = trees[j]
            if c1 <= c0:
                continue
            dr = r1 - r0  # >= 0 because j > i
            dc = c1 - c0  # > 0
            r2 = r1 + dc
            if r2 >= rows:
                continue
            c3 = c0 - dr
            if c3 < 0:
                continue
            c2 = c1 - dr
            r3 = r0 + dc
            # Note: 0 <= r3 <= r2 < rows, and 0 <= c3 < c2 < cols (since c2 = c3 + dc <= c1 - dr < cols)
            if has_tree[r2][c2] and has_tree[r3][c3]:
                count += 1
    return count


def run_tests() -> None:
    part1_examples = [
        ("#...#\n.....\n.....\n.....\n#...#", 1),
        (".#..#\n.....\n.....\n.#..#\n.....", 1),
        (".....\n.....\n.##..\n.##..\n.....", 1),
        ("#.###\n.##.#\n##.##\n.#.#.\n.##.#", 1),
        ("#..#\n.##.\n.##.\n#..#", 2),
        ("#...#\n.....\n..#.#\n.....\n#.#.#", 2),
        ("#...#..\n.......\n..#...#\n.......\n#...#..\n.......\n..#...#", 2),
        (".##..\n.##.#\n.....\n#.##.\n..##.", 2),
        ("#.#.#\n.....\n#.#.#\n.....\n#.#.#", 5),
        ("#####\n#####\n#####\n#####\n#####", 30),
    ]
    for idx, (grid, expected) in enumerate(part1_examples, 1):
        got = count_grid_aligned_squares(grid)
        assert got == expected, f"Part 1 example {idx} failed: expected {expected}, got {got}"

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
    for idx, (grid, expected) in enumerate(part2_examples, 1):
        got = count_all_squares(grid)
        assert got == expected, f"Part 2 example {idx} failed: expected {expected}, got {got}"

    # Verify known closed-form formula for full N x N grid of trees:
    # Number of all squares (including rotated) in an N x N grid of points is N^2 * (N^2 - 1) / 12
    for sz in range(1, 10):
        full_grid = "\n".join("#" * sz for _ in range(sz))
        expected_all = sz * sz * (sz * sz - 1) // 12
        expected_aligned = sum((sz - k) ** 2 for k in range(1, sz))
        assert count_all_squares(full_grid) == expected_all
        assert count_grid_aligned_squares(full_grid) == expected_aligned


def main() -> None:
    run_tests()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day03" / "puzzle_input.txt"
    text = input_path.read_text()
    part1 = count_grid_aligned_squares(text)
    part2 = count_all_squares(text)
    print(f"Part 1: {part1}")
    print(f"Part 2: {part2}")


if __name__ == "__main__":
    main()
