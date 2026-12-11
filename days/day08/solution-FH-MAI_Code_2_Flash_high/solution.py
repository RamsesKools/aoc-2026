from pathlib import Path


def length_after(seed_length: int, steps: int) -> int:
    return seed_length + steps * (steps + 1) // 2


def append_step(seed_length: int, position: int) -> int:
    """Find the step whose appended block contains position, or 0 if in seed."""
    if position <= seed_length:
        return 0

    low, high = 1, 1
    while length_after(seed_length, high) < position:
        high *= 2

    while low < high:
        mid = (low + high) // 2
        if length_after(seed_length, mid) < position:
            low = mid + 1
        else:
            high = mid

    return low


def char_at(seed: str, position: int) -> str:
    """Return a character without constructing the extended string."""
    k = position

    while k > len(seed):
        step = append_step(len(seed), k)
        length_before = len(seed) + (step - 1) * step // 2
        k = length_before + 2 * step - k

    return seed[k - 1]


def password_at(seed: str, password_start: int, password_length: int) -> str:
    return ''.join(char_at(seed, password_start + offset)
                   for offset in range(password_length))


def extend(seed: str, password_start: int, password_length: int) -> tuple[str, int]:
    text = seed
    required_length = password_start + password_length - 1
    step = 1

    while len(text) < required_length:
        start = step - 1
        text += text[start:start + step][::-1]
        step += 1

    password = text[password_start - 1:password_start - 1 + password_length]
    return password, step - 1


def solve(input_text: str, part: int = 1) -> str:
    params = {}
    for line in input_text.strip().splitlines():
        key, value = line.split(':', 1)
        params[key.strip()] = value.strip()

    password_start = int(params['Password start'])
    if part == 2:
        password_start += 100000000000000

    return password_at(params['Seed'], password_start,
                       int(params['Password length']))


if __name__ == '__main__':
    example_password, _ = extend('abcde', 60, 8)
    assert example_password == 'dceacbed'

    direct = 'abcde'
    for step in range(1, 400):
        direct += direct[step - 1:step - 1 + step][::-1]
        for position in range(1, len(direct) + 1):
            assert char_at('abcde', position) == direct[position - 1]

    assert password_at('abcde', 100000000000060, 8) == 'edebcaac'

    input_path = Path(__file__).resolve().parents[3] / 'inputs' / 'day08' / 'puzzle_input.txt'
    input_text = input_path.read_text()
    print('Part One:', solve(input_text, 1))
    print('Part Two:', solve(input_text, 2))
