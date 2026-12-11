from math import isqrt
from pathlib import Path


def password(seed: str, start: int, length: int) -> str:
    def letter(index: int) -> str:
        while index >= len(seed):
            offset = index - len(seed)
            # Find n with T(n-1) <= offset < T(n).
            n = (isqrt(8 * offset + 1) + 1) // 2
            index = 2 * n - 2 - (offset - n * (n - 1) // 2)
        return seed[index]

    return ''.join(letter(i) for i in range(start - 1, start - 1 + length))


def main() -> None:
    text = Path('inputs/day08/puzzle_input.txt').read_text()
    params = dict(line.split(': ', 1) for line in text.splitlines() if line.strip())
    seed = params['Seed']
    start = int(params['Password start'])
    length = int(params['Password length'])
    print(password(seed, start, length))
    print(password(seed, start + 100_000_000_000_000, length))


if __name__ == '__main__':
    main()
