from collections import Counter
from pathlib import Path


def least_common(ids: list[int]) -> tuple[int, list[tuple[int, int]]]:
    counts = Counter(ids)
    least_three = sorted(counts.items(), key=lambda item: item[1])[:3]
    if len(least_three) < 3:
        raise ValueError("input has fewer than three distinct IDs")
    product = least_three[0][0] * least_three[1][0] * least_three[2][0]
    return product, least_three


def most_common(ids: list[int]) -> tuple[int, list[tuple[int, int]]]:
    counts = Counter(ids)
    top_three = counts.most_common(3)
    if len(top_three) < 3:
        raise ValueError("input has fewer than three distinct IDs")
    product = top_three[0][0] * top_three[1][0] * top_three[2][0]
    return product, top_three


def main() -> None:
    root = Path(__file__).resolve().parents[3]
    input_path = root / "inputs/day01/puzzle_input.txt"
    ids = [int(line) for line in input_path.read_text().splitlines() if line.strip()]

    top_answer, top_three = most_common(ids)
    bottom_answer, bottom_three = least_common(ids)
    print(f"Top IDs: {top_three}")
    print(f"Part One: {top_answer}")
    print(f"Least IDs: {bottom_three}")
    print(f"Part Two: {bottom_answer}")


if __name__ == "__main__":
    main()
