from collections import Counter
from pathlib import Path


def solve(ids: list[int]) -> int:
    counts = Counter(ids)
    least = sorted(counts.items(), key=lambda item: item[1])[:3]
    if len(least) != 3:
        raise ValueError("The input has fewer than three distinct IDs")
    return least[0][0] * least[1][0] * least[2][0]


def read_ids(path: Path) -> list[int]:
    return [int(line) for line in path.read_text().splitlines() if line.strip()]


if __name__ == "__main__":
    example = [57, 57, 55, 57, 76, 78, 57, 45, 43, 78, 43, 76, 43, 78, 57, 45, 57, 76, 43, 43, 76]
    assert solve(example) == 193050

    input_path = Path(__file__).parents[3] / "inputs" / "day01" / "puzzle_input.txt"
    print(solve(read_ids(input_path)))
