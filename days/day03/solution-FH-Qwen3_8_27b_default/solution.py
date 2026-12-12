from pathlib import Path


def count_squares(rows):
    """Count grid-aligned squares whose four corners are all trees ('#').

    A square is defined by two rows r1 < r2 (top/bottom) and two columns
    c < c+s (left/right) with equal side length s = r2 - r1.
    """
    h = len(rows)
    tree = [[c == '#' for c in row] for row in rows]
    total = 0
    for r1 in range(h):
        for r2 in range(r1 + 1, h):
            s = r2 - r1  # side length
            # both top and bottom rows must contain columns c and c+s
            limit = min(len(tree[r1]), len(tree[r2]))
            for c in range(0, limit - s + 1):
                cs = c + s
                if cs >= len(tree[r1]) or cs >= len(tree[r2]):
                    continue
                if (tree[r1][c] and tree[r1][cs]
                        and tree[r2][c] and tree[r2][cs]):
                    total += 1
    return total


def parse(text):
    return [line.rstrip("\n") for line in text.strip().split("\n")]


EXAMPLES = [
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


def run_tests():
    for i, (text, expected) in enumerate(EXAMPLES, 1):
        got = count_squares(parse(text))
        status = "OK" if got == expected else "FAIL"
        print(f"example {i}: got {got}, expected {expected} -> {status}")
        assert got == expected, f"example {i} failed"
    print("all examples passed")


def main():
    run_tests()
    data = Path("inputs/day03/puzzle_input.txt").read_text()
    rows = parse(data)
    print(count_squares(rows))


if __name__ == "__main__":
    main()
