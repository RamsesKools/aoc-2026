from pathlib import Path


def stage_length(seed_length: int, step: int) -> int:
    return seed_length + step * (step + 1) // 2


def char_at(seed: str, position: int) -> str:
    """Return the 1-based character in the hypothetical extended string."""
    index = position
    if index <= len(seed):
        return seed[index - 1]

    while index > len(seed):
        lo, hi = 1, index
        while lo < hi:
            mid = (lo + hi) // 2
            if stage_length(len(seed), mid) >= index:
                hi = mid
            else:
                lo = mid + 1
        step = lo

        previous_length = stage_length(len(seed), step - 1)
        if index <= previous_length:
            # This position belongs to an earlier, but omitted, stage.
            # The loop above should normally prevent this, except for the
            # seed-only portion of a stage; move one stage back explicitly.
            step -= 1
            continue

        offset = index - previous_length - 1  # 0-based within append
        index = 2 * step - 1 - offset

        if index <= len(seed):
            return seed[index - 1]

    return seed[index - 1]


def parse_input(path: Path) -> tuple[str, int, int]:
    values = {}
    for line in path.read_text().strip().splitlines():
        key, value = line.split(':', 1)
        values[key.strip()] = value.strip()
    return values['Seed'], int(values['Password start']), int(values['Password length'])


def password(seed: str, start: int, length: int) -> str:
    return ''.join(char_at(seed, start + i) for i in range(length))


def main() -> None:
    assert password('abcde', 60, 8) == 'dceacbed'
    assert password('abcde', 100000000000060, 8) == 'edebcaac'

    seed, start, length = parse_input(Path('inputs/day08/puzzle_input.txt'))
    start += 100000000000000
    print(password(seed, start, length))


if __name__ == '__main__':
    main()
