"""Advent of Code 2026 day 3: Foggy Forest."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
INPUT = ROOT / "inputs" / "day03" / "puzzle_input.txt"


def parse(text: str) -> set[tuple[int, int]]:
    return {
        (r, c)
        for r, line in enumerate(text.strip().splitlines())
        for c, ch in enumerate(line.strip())
        if ch == "#"
    }


def count_squares(trees: set[tuple[int, int]]) -> int:
    """Count axis-aligned squares (side >= 1) with a tree on every corner."""
    rows: dict[int, list[int]] = {}
    for r, c in trees:
        rows.setdefault(r, []).append(c)
    total = 0
    for r, cols in rows.items():
        cols.sort()
        for i, c1 in enumerate(cols):
            for c2 in cols[i + 1 :]:
                d = c2 - c1
                if (r + d, c1) in trees and (r + d, c2) in trees:
                    total += 1
    return total


def count_rotated_squares(trees: set[tuple[int, int]]) -> int:
    """Count squares at any rotation with a tree on every corner.

    Every ordered pair (p, q) is taken as an edge; rotating p->q by 90 degrees
    gives the other two corners. Each square has four edges that point in a
    consistent rotational direction, so each square is found exactly 4 times.
    """
    pts = sorted(trees)
    total = 0
    for pr, pc in pts:
        for qr, qc in pts:
            dr, dc = qr - pr, qc - pc
            if dr == 0 and dc == 0:
                continue
            # rotate (dr, dc) by 90 degrees: (dc, -dr)
            if (pr + dc, pc - dr) in trees and (qr + dc, qc - dr) in trees:
                total += 1
    assert total % 4 == 0
    return total // 4


def part1(text: str) -> int:
    return count_squares(parse(text))


def part2(text: str) -> int:
    return count_rotated_squares(parse(text))


EXAMPLES_PART1 = [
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


EXAMPLES_PART2 = [
    ("#...#\n.....\n.....\n.....\n#...#", 1),
    (".#...\n....#\n.....\n#....\n...#.", 1),
    ("..#..\n.....\n#...#\n.....\n..#..", 1),
    ("....#..\n.......\n#......\n.......\n......#\n.......\n..#....", 1),
    ("#..#..#\n.......\n.......\n#..#..#\n.......\n.......\n#..#..#", 6),
    ("..#....\n....#..\n.#....#\n...#...\n#....#.\n..#....\n....#..", 6),
    ("#.###\n.##.#\n##.##\n.#.#.\n.##.#", 5),
    ("\n".join(["#######"] * 7), 196),
]


def test() -> None:
    for grid, expected in EXAMPLES_PART1:
        got = part1(grid)
        assert got == expected, f"part1 {grid!r}: expected {expected}, got {got}"
    print("All part 1 examples pass")
    for grid, expected in EXAMPLES_PART2:
        got = part2(grid)
        assert got == expected, f"part2 {grid!r}: expected {expected}, got {got}"
    print("All part 2 examples pass")


if __name__ == "__main__":
    test()
    text = INPUT.read_text()
    print("Part 1:", part1(text))
    print("Part 2:", part2(text))
