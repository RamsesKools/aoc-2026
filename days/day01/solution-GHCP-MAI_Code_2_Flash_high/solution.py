from collections import Counter
from pathlib import Path


def top_three_product(values: list[int]) -> tuple[list[tuple[int, int]], int]:
    counts = Counter(values)
    top_three = counts.most_common(3)
    product = top_three[0][0] * top_three[1][0] * top_three[2][0]
    return top_three, product


def bottom_three_product(values: list[int]) -> tuple[list[tuple[int, int]], int]:
    counts = Counter(values)
    bottom_three = sorted(counts.items(), key=lambda item: item[1])[:3]
    product = bottom_three[0][0] * bottom_three[1][0] * bottom_three[2][0]
    return bottom_three, product


def main() -> None:
    example = [57, 57, 55, 57, 76, 78, 57, 45, 43, 78, 43, 76, 43, 78, 57, 45, 57, 76, 43, 43, 76]

    example_top, example_top_product = top_three_product(example)
    assert {value for value, _ in example_top} == {57, 43, 76}
    assert example_top_product == 186276

    example_bottom, example_bottom_product = bottom_three_product(example)
    assert {value for value, _ in example_bottom} == {55, 45, 78}
    assert example_bottom_product == 193050

    input_path = Path(__file__).resolve().parents[3] / "inputs/day01/puzzle_input.txt"
    values = [int(line) for line in input_path.read_text().strip().splitlines()]

    top_three, top_product = top_three_product(values)
    bottom_three, bottom_product = bottom_three_product(values)
    print("Top three:", top_three)
    print("Top product:", top_product)
    print("Bottom three:", bottom_three)
    print("Bottom product:", bottom_product)


if __name__ == "__main__":
    main()
