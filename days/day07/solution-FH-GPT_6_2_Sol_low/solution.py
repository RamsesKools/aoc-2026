from fractions import Fraction
from pathlib import Path
import sys


def parse(text):
    rules = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        name, _, *args = line.split()
        rules[name] = args
    return rules


def solve(text, target='SHOVEL'):
    rules = parse(text)
    coords = {}
    active = set()
    stack = [(target, False)]
    while stack:
        name, expanded = stack.pop()
        if name in coords:
            continue
        first, *rest = rules[name]
        if first == 'at':
            coords[name] = tuple(map(Fraction, rest[0].split(',')))
            continue
        deps = (rest[0], rest[2]) if first == 'between' else (rest[1],)
        if not expanded:
            if name in active:
                raise ValueError(f'Cyclic dependency at {name}')
            active.add(name)
            stack.append((name, True))
            stack.extend((dep, False) for dep in deps)
            continue
        if len(deps) == 2:
            coords[name] = tuple((a + b) / 2 for a, b in zip(*(coords[d] for d in deps)))
        else:
            offset = map(int, first.split(','))
            coords[name] = tuple(a + b for a, b in zip(coords[deps[0]], offset))
        active.remove(name)
    return ','.join(map(str, coords[target]))


def solve_x(text):
    # Keep every equation, including multiple instructions for the same name.
    pivots = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        name, _, first, *rest = line.split()
        coeffs = {}
        terms = [(name, 1)]
        if first == 'between':
            terms = [(name, 2), (rest[0], -1), (rest[2], -1)]
            x = y = Fraction(0)
        else:
            x, y = map(Fraction, (rest[0] if first == 'at' else first).split(','))
            if first != 'at':
                terms.append((rest[1], -1))
        for var, value in terms:
            coeffs[var] = coeffs.get(var, Fraction(0)) + value
        coeffs = {var: c for var, c in coeffs.items() if c}
        while coeffs:
            # Eliminate every other variable before X.
            var = min(coeffs, key=lambda v: (v == 'X', v))
            factor = coeffs[var]
            if var not in pivots:
                pivots[var] = ({v: c / factor for v, c in coeffs.items()}, x / factor, y / factor)
                break
            row, px, py = pivots[var]
            x, y = x - factor * px, y - factor * py
            for v, c in row.items():
                remaining = coeffs.get(v, 0) - factor * c
                if remaining:
                    coeffs[v] = remaining
                else:
                    coeffs.pop(v, None)
        else:
            if x or y:
                raise ValueError('Inconsistent location instructions')
    if 'X' not in pivots:
        raise ValueError('X is not uniquely determined')
    _, x, y = pivots['X']
    return f'{x},{y}'


if __name__ == '__main__':
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('inputs/day07/puzzle_input.txt')
    text = path.read_text()
    print(solve(text))
    print(solve_x(text))
