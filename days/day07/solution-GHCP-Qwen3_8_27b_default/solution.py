"""Day 7 - Lava Flows.

Resolve coordinates from a system of affine 2D constraints (which may form
cycles and be over-determined):

  - "X is at a,b"         -> X = (a, b)
  - "Y is +d,+e from X"   -> Y = X + (d, e)
  - "Z is between X and Y" -> Z = (X + Y) / 2

Each line is an independent linear equation; a name may be constrained by
several lines. Part One asks for SHOVEL; Part Two asks for the location
literally named `X`, which appears only as an (otherwise free) source and is
pinned by the consistency of the whole system.

The integer-affine system is solved with Gaussian elimination (partial
pivoting) to reduced row echelon form. A coordinate is reported only when its
pivot row touches no free variable (so the value is provably unique) and its
value rounds to an integer; the whole system is also checked for consistency.
"""
import re

INPUT = "inputs/day07/puzzle_input.txt"

re_at = re.compile(r'^(\w+) is at (-?\d+),(-?\d+)$')
re_from = re.compile(r'^(\w+) is ([+-]?\d+),([+-]?\d+) from (\w+)$')
re_btw = re.compile(r'^(\w+) is between (\w+) and (\w+)$')


def build_system(path):
    """Return (var_index, eqs).

    var_index maps a name -> column index. Each eq is
    (coeff_dict{col: int}, rhs_x, rhs_y) with integer coefficients:
      at      : +1 Z, rhs=(vx, vy)
      from    : +1 Z, -1 src, rhs=(offx, offy)
      between : +2 Z, -1 a, -1 b, rhs=(0, 0)
    """
    names = set()
    raw = []
    for line in open(path).read().splitlines():
        line = line.strip()
        if not line:
            continue
        m = re_at.match(line)
        if m:
            t = m.group(1)
            raw.append(({t: 1}, int(m.group(2)), int(m.group(3))))
            names.add(t)
            continue
        m = re_from.match(line)
        if m:
            t = m.group(1)
            src = m.group(4)
            raw.append(({t: 1, src: -1}, int(m.group(2)), int(m.group(3))))
            names.update((t, src))
            continue
        m = re_btw.match(line)
        if m:
            t = m.group(1)
            a, b = m.group(2), m.group(3)
            raw.append(({t: 2, a: -1, b: -1}, 0, 0))
            names.update((t, a, b))
            continue
        raise ValueError(f"Unparsed line: {line}")

    var_index = {nm: i for i, nm in enumerate(sorted(names))}
    eqs = [({var_index[v]: c for v, c in coeff.items()}, rx, ry)
           for coeff, rx, ry in raw]
    return var_index, eqs


def rref(eqs, n, rhs_key, tol=1e-9):
    """Gaussian elimination to reduced row echelon form.

    Returns (pivots: {col: row}, values: {col: float}, free_cols: [col],
    mat) where `mat` is the fully reduced augmented matrix so a caller can
    inspect a pivot row's free-column coefficients.
    """
    m = len(eqs)
    mat = [[float(eqs[i][0].get(j, 0)) for j in range(n)]
           + [float(eqs[i][1 + rhs_key])] for i in range(m)]
    pivots = {}
    rank = 0
    for col in range(n):
        piv = None
        for i in range(rank, m):
            if abs(mat[i][col]) > tol:
                piv = i
                break
        if piv is None:
            continue
        mat[rank], mat[piv] = mat[piv], mat[rank]
        pv = mat[rank][col]
        for j in range(col, n + 1):
            mat[rank][j] /= pv
        for i in range(m):
            if i != rank and abs(mat[i][col]) > tol:
                f = mat[i][col]
                mat[i][col] = 0.0
                for j in range(col + 1, n + 1):
                    mat[i][j] -= f * mat[rank][j]
        pivots[col] = rank
        rank += 1
        if rank == m:
            break

    free_cols = [c for c in range(n) if c not in pivots]
    values = {c: mat[r][n] for c, r in pivots.items()}
    return pivots, values, free_cols, mat


def coordinate(var_index, eqs, name, tol=1e-6):
    """Return the unique (x, y) integer coordinate of `name`, or (None, None).

    A coordinate is reported only when its pivot row in the RREF has no
    non-zero free-variable columns (i.e. it does not depend on an
    under-determined variable) and its value rounds to an integer.
    """
    n = len(var_index)
    col = var_index[name]
    out = []
    for rhs_key in (0, 1):
        pivots, values, free_cols, mat = rref(eqs, n, rhs_key)
        if col not in pivots:
            out.append(None)  # under-determined: not a pivot column
            continue
        row = pivots[col]
        unique = all(abs(mat[row][fc]) <= tol for fc in free_cols)
        if not unique:
            out.append(None)
            continue
        v = values[col]
        iv = int(round(v))
        out.append(iv if abs(v - iv) <= tol else None)
    return out[0], out[1]


def check_consistency(var_index, eqs, tol=1e-6):
    """Return the max residual of the free=0 solution across all equations."""
    n = len(var_index)
    _, val_x, _, _ = rref(eqs, n, 0)
    _, val_y, _, _ = rref(eqs, n, 1)
    max_res = 0.0
    for ce, rx, ry in eqs:
        sx = sum(c * val_x.get(j, 0.0) for j, c in ce.items())
        sy = sum(c * val_y.get(j, 0.0) for j, c in ce.items())
        max_res = max(max_res, abs(sx - rx), abs(sy - ry))
    return max_res


def main():
    var_index, eqs = build_system(INPUT)

    res = check_consistency(var_index, eqs)
    assert res < 1e-6, f"system inconsistent, max residual {res}"

    if "SHOVEL" in var_index:
        sx = coordinate(var_index, eqs, "SHOVEL")
        assert None not in sx, "SHOVEL not uniquely determined"
        print(f"part1 SHOVEL: {sx[0]},{sx[1]}")

    xc = coordinate(var_index, eqs, "X")
    assert None not in xc, "X is not uniquely determined"
    print(f"part2 X: {xc[0]},{xc[1]}")


if __name__ == "__main__":
    main()
