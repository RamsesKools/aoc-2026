from math import isqrt
from pathlib import Path


def password(seed: str, start: int, length: int) -> str:
    word = seed
    step = 1
    offset = start - 1
    end = offset + length
    while len(word) < end:
        word += word[step - 1 : 2 * step - 1][::-1]
        step += 1
    return word[offset:end]


def letter_at(seed: str, index: int) -> str:
    while index >= len(seed):
        distance = index - len(seed)
        # Step n starts after n*(n-1)//2 appended letters.
        n = (isqrt(8 * distance + 1) + 1) // 2
        offset = distance - n * (n - 1) // 2
        # The reversed copy starts at source index 2*n-2.
        index = 2 * n - 2 - offset
    return seed[index]


def password_at(seed: str, start: int, length: int) -> str:
    return "".join(letter_at(seed, index) for index in range(start - 1, start - 1 + length))


def main() -> None:
    path = Path(__file__).resolve().parents[3] / "inputs/day08/puzzle_input.txt"
    params = dict(line.split(": ", 1) for line in path.read_text().splitlines())
    seed = params["Seed"]
    start = int(params["Password start"])
    length = int(params["Password length"])
    print(password(seed, start, length))
    print(password_at(seed, start + 100_000_000_000_000, length))


if __name__ == "__main__":
    main()
