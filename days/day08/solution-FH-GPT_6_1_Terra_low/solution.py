from math import isqrt
from pathlib import Path


def letter(seed: str, position: int) -> str:
    """Trace a one-based position back to its original seed letter."""
    while position > len(seed):
        distance = position - len(seed)
        step = (isqrt(8 * distance + 1) - 1) // 2
        if step * (step + 1) // 2 < distance:
            step += 1
        previous_length = len(seed) + step * (step - 1) // 2
        offset = position - previous_length
        position = 2 * step - offset
    return seed[position - 1]


def password(seed: str, start: int, length: int) -> str:
    return ''.join(letter(seed, p) for p in range(start, start + length))


def main() -> None:
    lines = Path('inputs/day08/puzzle_input.txt').read_text().splitlines()
    seed = lines[0].split(': ', 1)[1]
    start = int(lines[1].split(': ', 1)[1])
    length = int(lines[2].split(': ', 1)[1])
    print('Part 1:', password(seed, start, length))
    print('Part 2:', password(seed, start + 100_000_000_000_000, length))


if __name__ == '__main__':
    main()
