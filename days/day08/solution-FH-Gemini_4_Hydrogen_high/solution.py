import math
from pathlib import Path

PART2_OFFSET = 100_000_000_000_000


def extend_until(seed: str, min_len: int) -> str:
    s = seed
    n = 1
    while len(s) < min_len:
        if 2 * n - 1 > len(s):
            raise ValueError(f"String too short at step {n}: len={len(s)}")
        chunk = s[n - 1 : 2 * n - 1]
        s += chunk[::-1]
        n += 1
    return s


def char_at(seed: str, pos: int) -> str:
    """Return the 1-indexed character at `pos` in the extended string."""
    l0 = len(seed)
    p = pos
    while p > l0:
        d = p - l0
        n = math.isqrt(2 * d)
        while n * (n + 1) // 2 < d:
            n += 1
        while n * (n - 1) // 2 >= d:
            n -= 1
        l_prev = l0 + n * (n - 1) // 2
        if l_prev < 2 * n - 1:
            raise ValueError(f"Seed too short for step {n}")
        p = l_prev + 2 * n - p
    return seed[p - 1]


def solve(seed: str, start: int, length: int) -> str:
    return "".join(char_at(seed, start + i) for i in range(length))


def parse_input(text: str) -> tuple[str, int, int]:
    data = {}
    for line in text.strip().splitlines():
        k, v = line.split(":", 1)
        data[k.strip()] = v.strip()
    return (
        data["Seed"],
        int(data["Password start"]),
        int(data["Password length"]),
    )


def main() -> None:
    # Verify against brute-force extension for prefix positions
    for test_seed in ("abcde", "bckpswvt"):
        brute = extend_until(test_seed, 2000)
        fast = "".join(char_at(test_seed, i) for i in range(1, len(brute) + 1))
        assert fast == brute, f"Mismatch for seed {test_seed}"

    # Verify puzzle examples
    assert solve("abcde", 60, 8) == "dceacbed"
    assert solve("abcde", 60 + PART2_OFFSET, 8) == "edebcaac"

    input_path = Path("inputs/day08/puzzle_input.txt")
    seed, start, length = parse_input(input_path.read_text())

    ans1 = solve(seed, start, length)
    ans2 = solve(seed, start + PART2_OFFSET, length)
    print("Part 1:", ans1)
    print("Part 2:", ans2)


if __name__ == "__main__":
    main()
