from pathlib import Path
import re
import sys


def extend(seed: str, needed: int) -> str:
    s = seed
    n = 1
    while len(s) < needed:
        s += s[n - 1 : 2 * n - 1][::-1]
        n += 1
    return s


def password(seed: str, start: int, length: int) -> str:
    s = extend(seed, start - 1 + length)
    return s[start - 1 : start - 1 + length]


def parse(text: str) -> tuple[str, int, int]:
    seed = re.search(r"Seed:\s*(\S+)", text).group(1)
    start = int(re.search(r"Password start:\s*(\d+)", text).group(1))
    length = int(re.search(r"Password length:\s*(\d+)", text).group(1))
    return seed, start, length


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("inputs/day08/puzzle_input.txt")
    seed, start, length = parse(path.read_text())
    print(password(seed, start, length))


if __name__ == "__main__":
    main()
