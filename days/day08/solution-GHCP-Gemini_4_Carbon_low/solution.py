from math import isqrt
from pathlib import Path

PART2_OFFSET = 100_000_000_000_000


def parse_input(text: str) -> tuple[str, int, int]:
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    seed = lines[0].split(":", 1)[1].strip()
    start = int(lines[1].split(":", 1)[1].strip())
    length = int(lines[2].split(":", 1)[1].strip())
    return seed, start, length


def char_at(seed: str, pos: int) -> str:
    seed_len = len(seed)
    if seed_len == 1:
        return seed[0]
    while pos > seed_len:
        d = pos - seed_len
        step = (1 + isqrt(1 + 8 * (d - 1))) // 2
        prev_len = seed_len + step * (step - 1) // 2
        assert prev_len < pos <= prev_len + step
        offset = pos - prev_len - 1
        pos = (2 * step - 1) - offset
    return seed[pos - 1]


def solve(seed: str, start: int, length: int) -> str:
    return "".join(char_at(seed, p) for p in range(start, start + length))


def simulate_prefix(seed: str, min_len: int) -> str:
    s = seed
    step = 1
    while len(s) < min_len:
        chunk = s[step - 1 : 2 * step - 1]
        assert len(chunk) == step
        s += chunk[::-1]
        step += 1
    return s


def test_examples() -> None:
    example = """Seed: abcde
Password start: 60
Password length: 8
"""
    seed, start, length = parse_input(example)
    prefix = simulate_prefix(seed, 5000)
    assert "".join(char_at(seed, i + 1) for i in range(len(prefix))) == prefix
    assert solve(seed, start, length) == "dceacbed"
    assert solve(seed, start + PART2_OFFSET, length) == "edebcaac"


def main() -> None:
    test_examples()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day08" / "puzzle_input.txt"
    seed, start, length = parse_input(input_path.read_text())
    print("Part 1:", solve(seed, start, length))
    print("Part 2:", solve(seed, start + PART2_OFFSET, length))


if __name__ == "__main__":
    main()
