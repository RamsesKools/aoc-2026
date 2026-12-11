from fractions import Fraction as F
from pathlib import Path
import re

INPUT = Path(__file__).resolve().parents[3] / 'inputs/day07/puzzle_input.txt'


def solve(text, target):
    # Each row represents a linear equation with the same coefficients for
    # both coordinates. Reduce incrementally, using exact arithmetic.
    pivots = {}
    for line in text.splitlines():
        name, rule = line.split(' is ')
        terms = [(name, 1)]
        rhs = (F(0), F(0))
        if m := re.fullmatch(r'at ([+-]?\d+),([+-]?\d+)', rule):
            rhs = (F(m[1]), F(m[2]))
        elif m := re.fullmatch(r'([+-]?\d+),([+-]?\d+) from ([A-Z]+)', rule):
            terms.append((m[3], -1))
            rhs = (F(m[1]), F(m[2]))
        elif m := re.fullmatch(r'between ([A-Z]+) and ([A-Z]+)', rule):
            terms = [(name, 2), (m[1], -1), (m[2], -1)]
        else:
            raise ValueError(f'Invalid rule: {line}')
        row = {}
        for var, coeff in terms:
            row[var] = row.get(var, F(0)) + coeff
        row = {v: F(c) for v, c in row.items() if c}
        while row:
            pivot = min(row)
            if pivot not in pivots:
                coeff = row[pivot]
                pivots[pivot] = ({v: c / coeff for v, c in row.items()},
                                 tuple(x / coeff for x in rhs))
                break
            coeff = row[pivot]
            old, old_rhs = pivots[pivot]
            for v, c in old.items():
                row[v] = row.get(v, F(0)) - coeff * c
                if not row[v]:
                    del row[v]
            rhs = tuple(x - coeff * y for x, y in zip(rhs, old_rhs))
        else:
            if any(rhs):
                raise ValueError('Inconsistent equations')

    # Back-substitute only as needed; retain free variables symbolically so
    # cancellation can still prove a target uniquely determined.
    expressions = {}
    variables = set(pivots)
    variables.update(v for row, _ in pivots.values() for v in row)
    for v in sorted(variables, reverse=True):
        if v not in pivots:
            expressions[v] = ({v: F(1)}, (F(0), F(0)))
            continue
        row, rhs = pivots[v]
        free = {}
        for other, coeff in row.items():
            if other == v:
                continue
            other_free, other_rhs = expressions[other]
            rhs = tuple(x - coeff * y for x, y in zip(rhs, other_rhs))
            for var, value in other_free.items():
                free[var] = free.get(var, F(0)) - coeff * value
                if not free[var]:
                    del free[var]
        expressions[v] = free, rhs
    free, result = expressions[target]
    if free:
        raise ValueError(f'{target} is not uniquely determined: {free}')
    return result


if __name__ == '__main__':
    text = INPUT.read_text()
    for target in ('SHOVEL', 'X'):
        print(f"{target}: {','.join(map(str, solve(text, target)))}")
