import re
import os
from fractions import Fraction

def main():
    here = os.path.dirname(os.path.abspath(__file__))
    input_path = None
    for cand in [
        os.path.join(here, "..", "..", "..", "inputs", "day07", "puzzle_input.txt"),
        os.path.join(os.getcwd(), "inputs", "day07", "puzzle_input.txt"),
    ]:
        if os.path.exists(cand):
            input_path = cand
            break
    if input_path is None:
        raise SystemExit("input not found")

    lines = [l for l in open(input_path).read().splitlines() if l.strip()]
    re_at = re.compile(r'^(\w+) is at ([+-]?\d+),([+-]?\d+)$')
    re_from = re.compile(r'^(\w+) is ([+-]?\d+),([+-]?\d+) from (\w+)$')
    re_between = re.compile(r'^(\w+) is between (\w+) and (\w+)$')

    # Each constraint is one of:
    #   ('at', var, x, y)            var = (x, y)
    #   ('from', var, dx, dy, other) var = other + (dx, dy)
    #   ('between', var, x, y)       var = (x + y) / 2   ->  2*var - x - y = 0
    constraints = []
    for l in lines:
        m = re_at.match(l)
        if m:
            constraints.append(('at', m.group(1), Fraction(m.group(2)), Fraction(m.group(3))))
            continue
        m = re_from.match(l)
        if m:
            constraints.append(('from', m.group(1), Fraction(m.group(2)), Fraction(m.group(3)), m.group(4)))
            continue
        m = re_between.match(l)
        if m:
            constraints.append(('between', m.group(1), m.group(2), m.group(3)))
            continue
        raise SystemExit("Unparsed line: " + repr(l))

    # Solve the linear system independently for X-coords and Y-coords.
    # The system has a non-trivial nullspace (the "extra unrelated instructions"),
    # but a requested target is uniquely determined iff its coordinate has zero
    # coefficient on every free (nullspace) parameter.

    def build_axis(axis):
        eqs = []
        for c in constraints:
            if c[0] == 'at':
                _, var, x, y = c
                eqs.append(({var: Fraction(1)}, x if axis == 0 else y))
            elif c[0] == 'from':
                _, var, dx, dy, other = c
                d = dx if axis == 0 else dy
                eqs.append(({var: Fraction(1), other: Fraction(-1)}, d))
            else:
                _, var, x, y = c
                eqs.append(({var: Fraction(2), x: Fraction(-1), y: Fraction(-1)}, Fraction(0)))
        return eqs

    def solve(axis):
        eqs = build_axis(axis)
        # Gather columns in stable order.
        colidx = {}
        cols = []
        for eq in eqs:
            for var in eq[0]:
                if var not in colidx:
                    colidx[var] = len(cols); cols.append(var)
        ncol = len(cols)
        A = []
        for coeff, rhs in eqs:
            row = [Fraction(0)] * ncol
            for var, v in coeff.items():
                row[colidx[var]] = v
            A.append(row + [rhs])
        nrows = len(A)
        pivot_row = 0
        pivot_cols = []
        for c in range(ncol):
            r = None
            for i in range(pivot_row, nrows):
                if A[i][c] != 0:
                    r = i
                    break
            if r is None:
                continue
            A[pivot_row], A[r] = A[r], A[pivot_row]
            pv = A[pivot_row][c]
            A[pivot_row] = [x / pv for x in A[pivot_row]]
            for i in range(nrows):
                if i == pivot_row:
                    continue
                f = A[i][c]
                if f != 0:
                    A[i] = [A[i][j] - f * A[pivot_row][j] for j in range(ncol + 1)]
            pivot_cols.append(c)
            pivot_row += 1
        # Consistency check.
        for i in range(pivot_row, nrows):
            if A[i][ncol] != 0:
                raise SystemExit("inconsistent system")
        # Particular solution (free vars = 0).
        sol = [Fraction(0)] * ncol
        for pr, c in enumerate(pivot_cols):
            sol[c] = A[pr][ncol]
        # Nullspace basis.
        nullbasis = []
        for c in range(ncol):
            if c in pivot_cols:
                continue
            basis = [Fraction(0)] * ncol
            basis[c] = Fraction(1)
            for pr, pc in enumerate(pivot_cols):
                basis[pc] = -A[pr][c]
            nullbasis.append(basis)
        return cols, sol, nullbasis

    colsx, solx, nullx = solve(0)
    colsy, soly, nully = solve(1)
    ix = colsx.index('X')

    # X is uniquely determined: its coordinate must be independent of every free parameter.
    for b in nullx:
        if b[ix] != 0:
            raise SystemExit("X x-coordinate not determined")
    for b in nully:
        if b[ix] != 0:
            raise SystemExit("X y-coordinate not determined")

    x = solx[ix]
    y = soly[ix]
    if x.denominator != 1 or y.denominator != 1:
        raise SystemExit(f"X coordinate not integer: {x},{y}")

    print(f"{int(x)},{int(y)}")

if __name__ == "__main__":
    main()
