from collections import Counter
from pathlib import Path


def least_common_product(ids: list[int]) -> int:
    counts = Counter(ids)
    least = sorted(counts, key=lambda item: (counts[item], item))[:3]
    answer = 1
    for item in least:
        answer *= item
    return answer


def main() -> None:
    example_ids = [
        57, 57, 55, 57, 76, 78, 57, 45, 43, 78, 43, 76,
        43, 78, 57, 45, 57, 76, 43, 43, 76,
    ]
    assert least_common_product(example_ids) == 193050

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day01" / "puzzle_input.txt"
    ids = [int(line) for line in input_path.read_text().splitlines() if line.strip()]
    print(least_common_product(ids))


if __name__ == "__main__":
    main()
