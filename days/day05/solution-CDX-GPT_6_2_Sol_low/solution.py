from pathlib import Path


def press(value: int, button: str) -> int:
    if button == 'oct':
        return int(format(value, 'o'))
    if button == 'bksp':
        return value // 10
    if button.startswith('*'):
        return value * int(button[1:])
    if button.startswith('/'):
        return value // int(button[1:])
    if '->' in button:
        old, new = button.split('->')
        return int(str(value).replace(old, new))
    return int(f'{value}{button}')


def reachable(text: str, presses: int) -> set[int]:
    buttons = [token[1:-1] for token in text.split()]
    values = {0}
    for _ in range(presses):
        values |= {press(value, button) for value in values for button in buttons}
    return values


def reachable_four_digits(text: str) -> set[int]:
    buttons = [token[1:-1] for token in text.split()]
    seen = {0}
    pending = [0]
    while pending:
        value = pending.pop()
        for button in buttons:
            result = press(value, button)
            if result < 10_000 and result not in seen:
                seen.add(result)
                pending.append(result)
    return seen


if __name__ == '__main__':
    path = Path(__file__).resolve().parents[3] / 'inputs/day05/puzzle_input.txt'
    text = path.read_text()
    print(sum(reachable(text, 3)))
    print(sum(reachable_four_digits(text)))
