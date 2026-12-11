import math
from pathlib import Path


def extend_seed(seed: str, target_len: int) -> str:
    s = seed
    n = 1
    while len(s) < target_len:
        # 1-based Nth letter is index N-1, take N letters
        chunk = s[n - 1 : 2 * n - 1]
        s += chunk[::-1]
        n += 1
    return s


def char_at(seed: str, idx: int) -> str:
    l0 = len(seed)
    while idx >= l0:
        d = idx - l0
        n = (math.isqrt(8 * d + 1) + 1) // 2
        l_prev = l0 + n * (n - 1) // 2
        k = idx - l_prev
        idx = 2 * n - 2 - k
    return seed[idx]


def solve_part1(seed: str, start: int, length: int) -> str:
    s = extend_seed(seed, start - 1 + length)
    return s[start - 1 : start - 1 + length]


def solve_part2(seed: str, start: int, length: int) -> str:
    actual_start = start + 100_000_000_000_000
    return "".join(char_at(seed, actual_start - 1 + i) for i in range(length))


def parse_input(text: str) -> tuple[str, int, int]:
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    seed = lines[0].split(": ")[1]
    start = int(lines[1].split(": ")[1])
    length = int(lines[2].split(": ")[1])
    return seed, start, length


def main() -> None:
    # Test examples
    assert solve_part1("abcde", 60, 8) == "dceacbed"
    assert solve_part2("abcde", 60, 8) == "edebcaac"

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day08" / "puzzle_input.txt"
    seed, start, length = parse_input(input_path.read_text())
    print("Part 1:", solve_part1(seed, start, length))
    print("Part 2:", solve_part2(seed, start, length))


if __name__ == "__main__":
    main()
