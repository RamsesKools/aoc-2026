import re
import sys
from pathlib import Path

MAX = 9999  # screen shows at most 4 digits


def parse_buttons(text):
    buttons = []
    for tok in text.replace('\n', ' ').split():
        m = re.fullmatch(r'\[(.+)\]', tok)
        if m:
            buttons.append(m.group(1))
    return buttons


def raw_button(value, btn):
    """Apply a button without the 4-digit cap; return the resulting value,
    or None if the button would exceed 4 digits (it then does nothing)."""
    if btn == 'oct':
        r = int(oct(value)[2:])
        return r if r <= MAX else None
    if btn == 'bksp':
        s = str(value)
        return 0 if len(s) <= 1 else int(s[:-1])
    if btn[0] == '*':
        r = value * int(btn[1:])
        return r if r <= MAX else None
    if btn[0] == '/':
        r = value // int(btn[1:])
        return r if r <= MAX else None
    if '->' in btn:
        a, b = btn.split('->')
        s = str(value).replace(a, b)
        r = int(s) if s else 0
        return r if r <= MAX else None
    # plain [A]: append A
    a = int(btn)
    r = a if value == 0 else value * (10 ** len(str(a))) + a
    return r if r <= MAX else None


def reachable_fixpoint(buttons):
    """All distinct values reachable with any number of presses (4-digit cap)."""
    seen = {0}
    frontier = [0]
    while frontier:
        nxt = []
        for v in frontier:
            for b in buttons:
                r = raw_button(v, b)
                if r is not None and r not in seen:
                    seen.add(r)
                    nxt.append(r)
        frontier = nxt
    return seen


def solve(text, fixpoint=True):
    buttons = parse_buttons(text)
    if fixpoint:
        nums = reachable_fixpoint(buttons)
    else:
        seen = {0}
        current = {0}
        for _ in range(3):
            nxt = set()
            for v in current:
                for b in buttons:
                    r = raw_button(v, b)
                    if r is not None:
                        nxt.add(r)
            current = nxt
            seen |= nxt
        nums = seen
    return sum(nums), len(nums)


if __name__ == '__main__':
    if len(sys.argv) > 1:
        text = Path(sys.argv[1]).read_text()
    else:
        text = Path('inputs/day05/puzzle_input.txt').read_text()
    part = sys.argv[2] if len(sys.argv) > 2 else '2'
    total, count = solve(text, fixpoint=(part == '2'))
    print(total)
    print(count, file=sys.stderr)
