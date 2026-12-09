"""Day 7: Lava Flows - locate SHOVEL (Part One) and X (Part Two) from the instructions.

Every statement is a linear equation on the coordinates of named locations:

- ``A is at x,y``            -> A = (x, y)
- ``A is dx,dy from B``      -> A - B = (dx, dy)
- ``A is between B and C``   -> 2A - B - C = (0, 0)

Each axis is solved on its own with exact rational Gaussian elimination. A
location is known only if the equations fix its coordinate; locations that the
instructions leave open stay unknown. After solving, every statement is checked
against the solved coordinates, so a contradiction is reported instead of
silently producing an answer.
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

# Exact rational coordinates: a "halfway" statement can produce a half-integer
# point. Such a point only matters if it lies on the path to a target.
Point = tuple[Fraction, Fraction]

ROOT = Path(__file__).resolve().parents[3]
INPUT_PATH = ROOT / "inputs" / "day07" / "puzzle_input.txt"
TARGET = "SHOVEL"  # Part One
BURIED_TARGET = "X"  # Part Two

AT_RE = re.compile(r"^(\w+) is at (-?\d+),(-?\d+)$")
OFFSET_RE = re.compile(r"^(\w+) is ([+-]\d+),([+-]\d+) from (\w+)$")
BETWEEN_RE = re.compile(r"^(\w+) is between (\w+) and (\w+)$")


@dataclass(frozen=True)
class At:
    name: str
    point: Point


@dataclass(frozen=True)
class Offset:
    name: str
    delta: Point
    base: str


@dataclass(frozen=True)
class Between:
    name: str
    a: str
    b: str


Fact = At | Offset | Between


class ContradictionError(ValueError):
    """Raised when the statements disagree about a location's coordinates."""


def parse(text: str) -> list[Fact]:
    facts: list[Fact] = []
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line:
            continue
        if m := AT_RE.match(line):
            facts.append(At(m[1], (Fraction(m[2]), Fraction(m[3]))))
        elif m := OFFSET_RE.match(line):
            facts.append(Offset(m[1], (Fraction(m[2]), Fraction(m[3])), m[4]))
        elif m := BETWEEN_RE.match(line):
            facts.append(Between(m[1], m[2], m[3]))
        else:
            raise ValueError(f"line {number}: cannot parse {raw!r}")
    return facts


def _add(p: Point, q: Point) -> Point:
    return (p[0] + q[0], p[1] + q[1])


def _sub(p: Point, q: Point) -> Point:
    return (p[0] - q[0], p[1] - q[1])


def _fmt(p: Point) -> str:
    return f"{p[0]},{p[1]}"


# One linear equation: sum(coeffs[name] * value[name]) == const, for one axis.
Equation = tuple[dict[str, Fraction], Fraction]


def _equations(facts: list[Fact], axis: int) -> list[Equation]:
    eqs: list[Equation] = []
    for fact in facts:
        if isinstance(fact, At):
            eqs.append(({fact.name: Fraction(1)}, fact.point[axis]))
        elif isinstance(fact, Offset):
            eqs.append(
                ({fact.name: Fraction(1), fact.base: Fraction(-1)}, fact.delta[axis])
            )
        else:
            eqs.append(
                (
                    {fact.name: Fraction(2), fact.a: Fraction(-1), fact.b: Fraction(-1)},
                    Fraction(0),
                )
            )
    return eqs


def solve_axis(facts: list[Fact], axis: int) -> dict[str, Fraction]:
    """Solve one axis by Gauss-Jordan elimination; return only the fixed values.

    Pivot rows are kept fully reduced: each pivot variable appears only in its own
    row, and every other term in that row is a free (not yet fixed) variable.
    """
    pivots: dict[str, tuple[dict[str, Fraction], Fraction]] = {}

    for coeffs, const in _equations(facts, axis):
        row = {k: v for k, v in coeffs.items() if v}
        # Substitute away every pivot variable already in the row.
        for var in [v for v in row if v in pivots]:
            factor = row.pop(var)
            p_coeffs, p_const = pivots[var]
            for k, v in p_coeffs.items():
                if k == var:
                    continue
                row[k] = row.get(k, Fraction(0)) - factor * v
            const -= factor * p_const
        row = {k: v for k, v in row.items() if v}

        if not row:
            if const != 0:
                raise ContradictionError(f"inconsistent equation (axis {axis}): {const}")
            continue

        # Choose a pivot and normalise so its coefficient is 1.
        pivot = min(row)
        scale = row[pivot]
        row = {k: v / scale for k, v in row.items()}
        const = const / scale

        # Keep existing pivot rows reduced with respect to the new pivot.
        for var, (coeffs_, const_) in list(pivots.items()):
            if pivot in coeffs_:
                factor = coeffs_.pop(pivot)
                for k, v in row.items():
                    if k != pivot:
                        coeffs_[k] = coeffs_.get(k, Fraction(0)) - factor * v
                coeffs_ = {k: v for k, v in coeffs_.items() if v}
                pivots[var] = (coeffs_, const_ - factor * const)
        pivots[pivot] = (row, const)

    fixed: dict[str, Fraction] = {}
    for var, (coeffs, const) in pivots.items():
        if set(coeffs) == {var}:
            fixed[var] = const
    return fixed


def resolve(facts: list[Fact]) -> dict[str, Point]:
    """Return every location whose coordinates the instructions fix exactly."""
    xs = solve_axis(facts, 0)
    ys = solve_axis(facts, 1)
    return {name: (xs[name], ys[name]) for name in xs.keys() & ys.keys()}


def verify(facts: list[Fact], known: dict[str, Point]) -> tuple[int, list[str]]:
    """Check every statement whose locations are all known. Returns (checked, problems)."""
    checked = 0
    problems: list[str] = []
    for fact in facts:
        if isinstance(fact, At):
            names = [fact.name]
        elif isinstance(fact, Offset):
            names = [fact.name, fact.base]
        else:
            names = [fact.name, fact.a, fact.b]
        if not all(n in known for n in names):
            continue
        checked += 1

        if isinstance(fact, At):
            ok = known[fact.name] == fact.point
        elif isinstance(fact, Offset):
            ok = known[fact.name] == _add(known[fact.base], fact.delta)
        else:
            a, b, z = known[fact.a], known[fact.b], known[fact.name]
            ok = _add(a, b) == (2 * z[0], 2 * z[1])
        if not ok:
            problems.append(repr(fact))
    return checked, problems


def locate(text: str, target: str) -> tuple[Point, int, int, int]:
    """Return the target's coordinates plus (total, checked, unchecked) statement counts."""
    facts = parse(text)
    known = resolve(facts)
    if target not in known:
        raise ValueError(f"{target} is not fixed by the instructions")
    checked, problems = verify(facts, known)
    if problems:
        raise ContradictionError(
            f"{len(problems)} statement(s) disagree with the solved coordinates, "
            f"first: {problems[0]}"
        )
    return known[target], len(facts), checked, len(facts) - checked


EXAMPLE = """\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""
EXAMPLE_ANSWER = (10185, 13797)


def main() -> None:
    # The worked example from the puzzle must reproduce the stated answer.
    example_point, _, _, _ = locate(EXAMPLE, TARGET)
    if example_point != EXAMPLE_ANSWER:
        sys.exit(f"example failed: got {example_point}, expected {EXAMPLE_ANSWER}")
    print(f"example ok: {_fmt(example_point)}")

    text = INPUT_PATH.read_text()
    for part, target in ((1, TARGET), (2, BURIED_TARGET)):
        point, total, checked, unchecked = locate(text, target)
        print(
            f"part {part} ({target}): statements: {total}, verified against solved "
            f"coordinates: {checked}, not checkable (names never fixed): {unchecked}"
        )
        if point[0].denominator != 1 or point[1].denominator != 1:
            sys.exit(f"target is not on integer coordinates: {_fmt(point)}")
        print(f"{int(point[0])},{int(point[1])}")


if __name__ == "__main__":
    main()
