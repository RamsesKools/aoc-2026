from pathlib import Path
from collections import deque
import re


def press(value: int, button: str) -> int:
    if button == 'oct':
        return int(oct(value)[2:])
    if button == 'bksp':
        return value // 10
    if button.startswith('*'):
        return value * int(button[1:])
    if button.startswith('/'):
        return value // int(button[1:])
    if '->' in button:
        old, new = button.split('->')
        return int(str(value).replace(old, new))
    return int(str(value) + button) if value else int(button)


def solve(text: str, presses: int = 3) -> int:
    buttons = re.findall(r'\[([^\]]+)\]', text)
    reachable = {0}
    for _ in range(presses):
        reachable |= {press(value, button) for value in reachable for button in buttons}
    return sum(reachable)


def solve_part2(text: str) -> int:
    buttons = re.findall(r'\[([^\]]+)\]', text)
    reachable = {0}
    queue = deque([0])
    while queue:
        value = queue.popleft()
        for button in buttons:
            result = press(value, button)
            if result <= 9999 and result not in reachable:
                reachable.add(result)
                queue.append(result)
    return sum(reachable)


if __name__ == '__main__':
    example = '[9] [*9] [/2] [1->9] [oct] [bksp]'
    assert solve(example) == 4268
    assert solve_part2(example) == 35332647
    path = Path('inputs/day05/puzzle_input.txt')
    text = path.read_text()
    print('Part 1:', solve(text))
    print('Part 2:', solve_part2(text))
