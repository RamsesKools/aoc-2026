import math
from pathlib import Path


def parse_input(text: str) -> tuple[str, int, int]:
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    seed = lines[0].split(":", 1)[1].strip()
    start = int(lines[1].split(":", 1)[1].strip())
    length = int(lines[2].split(":", 1)[1].strip())
    return seed, start, length


def get_char(seed: str, pos: int) -> str:
    l0 = len(seed)
    while pos > l0:
        d = pos - l0
        n = (math.isqrt(8 * d - 7) + 1) // 2
        prev_len = l0 + (n - 1) * n // 2
        k = pos - (prev_len + 1)
        pos = (2 * n - 1) - k
    return seed[pos - 1]


def solve(seed: str, start: int, length: int) -> str:
    return "".join(get_char(seed, pos) for pos in range(start, start + length))


def main() -> None:
    assert solve("abcde", 60, 8) == "dceacbed"
    assert solve("abcde", 100000000000060, 8) == "edebcaac"

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day08" / "puzzle_input.txt"
    seed, start, length = parse_input(input_path.read_text())
    ans1 = solve(seed, start, length)
    ans2 = solve(seed, start + 100000000000000, length)
    print(f"Part 1: {ans1}")
    print(f"Part 2: {ans2}")


if __name__ == "__main__":
    main()
