from pathlib import Path


def length_after(seed_length: int, steps: int) -> int:
    return seed_length + steps * (steps + 1) // 2


def steps_needed(seed_length: int, needed_length: int) -> int:
    low = 0
    high = 1
    while length_after(seed_length, high) < needed_length:
        high *= 2

    while low < high:
        mid = (low + high) // 2
        if length_after(seed_length, mid) >= needed_length:
            high = mid
        else:
            low = mid + 1
    return low


def char_at(seed: str, position: int, max_steps: int) -> str:
    if position <= len(seed):
        return seed[position - 1]

    low = 1
    high = max_steps
    while low < high:
        mid = (low + high) // 2
        if length_after(len(seed), mid) >= position:
            high = mid
        else:
            low = mid + 1
    step = low

    previous_length = length_after(len(seed), step - 1)
    if position <= previous_length:
        raise AssertionError('Position should belong to the found step')

    source = length_after(len(seed), step) + step - position
    if not 1 <= source <= previous_length:
        raise AssertionError('Invalid backward source position')
    return char_at(seed, source, step - 1)


def password(seed: str, password_start: int, password_length: int) -> str:
    needed = password_start + password_length - 1
    steps = steps_needed(len(seed), needed)
    return ''.join(char_at(seed, position, steps)
                   for position in range(password_start, needed + 1))


def parse_params(path: Path) -> tuple[str, int, int]:
    values = {}
    for line in path.read_text().strip().splitlines():
        key, value = line.split(':', 1)
        values[key.strip()] = value.strip()

    return values['Seed'], int(values['Password start']), int(values['Password length'])


if __name__ == '__main__':
    assert password('abcde', 60, 8) == 'dceacbed'
    assert password('abcde', 100000000000060, 8) == 'edebcaac'

    seed, start, length = parse_params(Path('inputs/day08/puzzle_input.txt'))
    print(password(seed, start + 100000000000000, length))
