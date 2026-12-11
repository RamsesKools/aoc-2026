import re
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
    return value * 10 ** len(button) + int(button)


def reachable(buttons: list[str], presses: int) -> set[int]:
    layer = {0}
    seen = layer.copy()
    for _ in range(presses):
        layer = {press(value, button) for value in layer for button in buttons}
        seen.update(layer)
    return seen


def reachable_four_digits(buttons: list[str]) -> set[int]:
    seen = {0}
    pending = [0]
    while pending:
        value = pending.pop()
        for button in buttons:
            result = press(value, button)
            # Overflow leaves the display unchanged, so it adds no new state.
            if result <= 9999 and result not in seen:
                seen.add(result)
                pending.append(result)
    return seen


def parse_buttons(text: str) -> list[str]:
    return re.findall(r'\[([^\]]+)\]', text)


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[3]
    buttons = parse_buttons((root / 'inputs/day05/puzzle_input.txt').read_text())
    print(sum(reachable(buttons, 3)))
    print(sum(reachable_four_digits(buttons)))
