from pathlib import Path
import re


def length_after(seed_length: int, steps: int) -> int:
    return seed_length + steps * (steps + 1) // 2


def char_at(seed: str, position: int) -> str:
    """Return a one-based character without constructing the expanded string."""
    if position < 1:
        raise ValueError("positions are one-based")
    n = len(seed)
    if position <= n:
        return seed[position - 1]

    while position > n:
        # Find the first step whose resulting string contains this position.
        lo, hi = 1, 1
        while length_after(n, hi) < position:
            hi *= 2
        while lo < hi:
            mid = (lo + hi) // 2
            if length_after(n, mid) >= position:
                hi = mid
            else:
                lo = mid + 1

        step = lo
        previous_length = length_after(n, step - 1)
        offset = position - previous_length
        # The appended block reverses source positions step..2*step-1.
        position = 2 * step - offset
    return seed[position - 1]



def password(seed: str, start: int, length: int) -> str:
    return "".join(char_at(seed, position) for position in range(start, start + length))


def main() -> None:
    assert password("abcde", 60, 8) == "dceacbed"
    assert password("abcde", 100000000000060, 8) == "edebcaac"

    data = Path("inputs/day08/puzzle_input.txt").read_text()
    seed = re.search(r"Seed: (\w+)", data).group(1)
    start = int(re.search(r"Password start: (\d+)", data).group(1))
    length = int(re.search(r"Password length: (\d+)", data).group(1))
    print(password(seed, start + 100000000000000, length))


if __name__ == "__main__":
    main()
