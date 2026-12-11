from math import isqrt
from pathlib import Path

PART2_OFFSET = 100_000_000_000_000


def parse_input(text: str) -> tuple[str, int, int]:
    seed = ""
    start = 0
    length = 0
    for line in text.strip().splitlines():
        key, value = line.split(":", 1)
        key = key.strip().lower()
        value = value.strip()
        if key == "seed":
            seed = value
        elif key == "password start":
            start = int(value)
        elif key == "password length":
            length = int(value)
    return seed, start, length


def simulate_prefix(seed: str, target_len: int) -> str:
    buf = list(seed)
    step = 1
    while len(buf) < target_len:
        chunk = buf[step - 1 : 2 * step - 1]
        if len(chunk) < step:
            raise ValueError(f"String too short at step {step}: len={len(buf)}")
        buf.extend(reversed(chunk))
        step += 1
    return "".join(buf)


def char_at(seed: str, idx: int) -> str:
    seed_len = len(seed)
    while idx >= seed_len:
        m = idx - seed_len
        n = (isqrt(8 * m + 1) + 1) // 2
        k = m - n * (n - 1) // 2
        idx = 2 * n - 2 - k
    return seed[idx]


def solve_password(seed: str, start: int, length: int) -> str:
    return "".join(char_at(seed, start - 1 + i) for i in range(length))


def solve_part1(seed: str, start: int, length: int) -> str:
    extended = simulate_prefix(seed, start - 1 + length)
    return extended[start - 1 : start - 1 + length]


def solve_part2(seed: str, start: int, length: int) -> str:
    return solve_password(seed, start + PART2_OFFSET, length)


def run_tests() -> None:
    example_input = """Seed: abcde
Password start: 60
Password length: 8
"""
    seed, start, length = parse_input(example_input)
    assert (seed, start, length) == ("abcde", 60, 8)
    assert solve_part1(seed, start, length) == "dceacbed"
    assert solve_password(seed, start, length) == "dceacbed"

    simulated = simulate_prefix(seed, 500)
    assert "".join(char_at(seed, i) for i in range(len(simulated))) == simulated

    assert solve_part2(seed, start, length) == "edebcaac"


def main() -> None:
    run_tests()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day08" / "puzzle_input.txt"
    seed, start, length = parse_input(input_path.read_text(encoding="utf-8"))
    part1_answer = solve_part1(seed, start, length)
    assert solve_password(seed, start, length) == part1_answer
    part2_answer = solve_part2(seed, start, length)
    print(f"Part 1: {part1_answer}")
    print(f"Part 2: {part2_answer}")


if __name__ == "__main__":
    main()
