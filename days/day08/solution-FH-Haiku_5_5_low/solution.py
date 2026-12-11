import re
import sys
from pathlib import Path


def extend(seed: str, needed: int) -> str:
    s = list(seed)
    step = 1
    while len(s) < needed:
        start = step - 1
        s.extend(reversed(s[start:start + step]))
        step += 1
    return "".join(s)


def password(seed: str, start: int, length: int) -> str:
    s = extend(seed, start - 1 + length)
    return s[start - 1:start - 1 + length]


def main() -> None:
    if len(sys.argv) > 1:
        text = Path(sys.argv[1]).read_text()
    else:
        text = (Path(__file__).resolve().parents[3] / "inputs/day08/puzzle_input.txt").read_text()
    seed = re.search(r"Seed:\s*(\S+)", text).group(1)
    start = int(re.search(r"Password start:\s*(\d+)", text).group(1))
    length = int(re.search(r"Password length:\s*(\d+)", text).group(1))
    print(password(seed, start, length))


if __name__ == "__main__":
    main()
