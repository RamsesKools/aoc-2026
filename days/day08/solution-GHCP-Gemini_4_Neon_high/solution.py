from math import isqrt
from pathlib import Path


def parse_input(text: str) -> tuple[str, int, int]:
    seed = ""
    start = 0
    length = 0
    for line in text.strip().splitlines():
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if key == "Seed":
            seed = value
        elif key == "Password start":
            start = int(value)
        elif key == "Password length":
            length = int(value)
    return seed, start, length


def extend_simulate(seed: str, min_length: int) -> str:
    chars = list(seed)
    step = 1
    while len(chars) < min_length:
        # 1-based Nth letter is at 0-based index step - 1
        segment = chars[step - 1 : 2 * step - 1]
        chars.extend(reversed(segment))
        step += 1
    return "".join(chars)


def char_at(seed: str, pos: int) -> str:
    """Return the 1-based pos-th character of the extended string."""
    l0 = len(seed)
    while pos > l0:
        d = pos - l0
        # Find smallest n >= 1 such that n*(n+1)//2 >= d
        n = (isqrt(8 * d - 7) + 1) // 2
        while n * (n + 1) // 2 < d:
            n += 1
        while (n - 1) * n // 2 >= d:
            n -= 1
        start_n = l0 + (n - 1) * n // 2 + 1
        offset = pos - start_n
        pos = 2 * n - 1 - offset
    return seed[pos - 1]


PART2_OFFSET = 100_000_000_000_000


def solve_part1(seed: str, start: int, length: int) -> str:
    return "".join(char_at(seed, p) for p in range(start, start + length))


def solve_part2(seed: str, start: int, length: int) -> str:
    return solve_part1(seed, start + PART2_OFFSET, length)


def test_examples() -> None:
    expected_steps = [
        "abcdea",
        "abcdeacb",
        "abcdeacbedc",
        "abcdeacbedccaed",
        "abcdeacbedccaedebcae",
        "abcdeacbedccaedebcaecdebca",
        "abcdeacbedccaedebcaecdebcaaccdebc",
        "abcdeacbedccaedebcaecdebcaaccdebcdeaccdeb",
        "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccde",
        "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccd",
        "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc",
    ]
    chars = list("abcde")
    for step, expected in enumerate(expected_steps, start=1):
        chars.extend(reversed(chars[step - 1 : 2 * step - 1]))
        got = "".join(chars)
        assert got == expected, f"Step {step} mismatch: {got} != {expected}"

    full = expected_steps[-1]
    for p in range(1, len(full) + 1):
        assert char_at("abcde", p) == full[p - 1], f"char_at mismatch at {p}"

    assert solve_part1("abcde", 60, 8) == "dceacbed"
    assert solve_part2("abcde", 60, 8) == "edebcaac"

    # Cross-check char_at against direct simulation up to 20,000 characters
    sim_large = extend_simulate("abcde", 20_000)
    for p in range(1, len(sim_large) + 1):
        assert char_at("abcde", p) == sim_large[p - 1], f"Large mismatch at {p}"


def main() -> None:
    test_examples()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day08" / "puzzle_input.txt"
    seed, start, length = parse_input(input_path.read_text())

    # Cross-check simulation and char_at on puzzle input
    simulated = extend_simulate(seed, start + length - 1)
    sim_answer = simulated[start - 1 : start - 1 + length]
    part1_answer = solve_part1(seed, start, length)
    assert sim_answer == part1_answer, f"Mismatch: {sim_answer} != {part1_answer}"

    part2_answer = solve_part2(seed, start, length)

    print(f"Part 1: {part1_answer}")
    print(f"Part 2: {part2_answer}")


if __name__ == "__main__":
    main()
