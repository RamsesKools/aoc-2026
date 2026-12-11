import math
from pathlib import Path


def parse_input(text: str) -> tuple[str, int, int]:
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    seed = ""
    start = 0
    length = 0
    for line in lines:
        if line.startswith("Seed:"):
            seed = line.split(":", 1)[1].strip()
        elif line.startswith("Password start:"):
            start = int(line.split(":", 1)[1].strip())
        elif line.startswith("Password length:"):
            length = int(line.split(":", 1)[1].strip())
    return seed, start, length


def char_at(seed: str, pos: int) -> str:
    l0 = len(seed)
    while pos > l0:
        m = pos - l0
        n = (math.isqrt(8 * m - 1) + 1) // 2
        prev_len = l0 + (n - 1) * n // 2
        r = pos - prev_len
        pos = 2 * n - r
    return seed[pos - 1]


def solve(seed: str, start: int, length: int) -> str:
    return "".join(char_at(seed, start + i) for i in range(length))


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
