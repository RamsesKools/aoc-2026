from collections import Counter
from math import prod
from pathlib import Path


def solve_part1(lines: list[str]) -> int:
    ids = [int(line.strip()) for line in lines if line.strip()]
    counts = Counter(ids)
    top3 = [item for item, _ in counts.most_common(3)]
    return prod(top3)


def solve_part2(lines: list[str]) -> int:
    ids = [int(line.strip()) for line in lines if line.strip()]
    counts = Counter(ids)
    bottom3 = [item for item, _ in counts.most_common()[:-4:-1]]
    return prod(bottom3)


def main() -> None:
    example = [
        "57", "57", "55", "57", "76", "78", "57",
        "45", "43", "78", "43", "76", "43", "78",
        "57", "45", "57", "76", "43", "43", "76",
    ]
    assert solve_part1(example) == 186276, f"Expected 186276, got {solve_part1(example)}"
    assert solve_part2(example) == 193050, f"Expected 193050, got {solve_part2(example)}"

    input_path = Path("inputs/day01/puzzle_input.txt")
    lines = input_path.read_text().splitlines()
    print("Part 1:", solve_part1(lines))
    print("Part 2:", solve_part2(lines))


if __name__ == "__main__":
    main()
