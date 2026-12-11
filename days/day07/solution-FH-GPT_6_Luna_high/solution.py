import re
import sys
from fractions import Fraction
from pathlib import Path


AT = re.compile(r"^(\w+) is at (-?\d+),(-?\d+)$")
OFFSET = re.compile(r"^(\w+) is ([+-]\d+),([+-]\d+) from (\w+)$")
BETWEEN = re.compile(r"^(\w+) is between (\w+) and (\w+)$")


def parse(text):
    rules = []
    for line in text.splitlines():
        line = line.strip()
        if m := AT.fullmatch(line):
            name, x, y = m.groups()
            rules.append(("at", name, (int(x), int(y))))
        elif m := OFFSET.fullmatch(line):
            name, dx, dy, parent = m.groups()
            rules.append(("offset", name, parent, (int(dx), int(dy))))
        elif m := BETWEEN.fullmatch(line):
            name, left, right = m.groups()
            rules.append(("between", name, left, right))
    return rules


def solve_linear_target(rules, target):
    """Solve exact coordinate constraints for a target, including cyclic rules."""
    labels = {rule[1] for rule in rules}
    for rule in rules:
        if rule[0] == "offset":
            labels.add(rule[2])
        elif rule[0] == "between":
            labels.update(rule[2:4])
    if target not in labels:
        raise ValueError(f"Unknown location: {target}")

    parent = {label: label for label in labels}
    weight = {label: (0, 0) for label in labels}  # coord(label) = coord(parent) + weight

    def find(label):
        if parent[label] != label:
            old_parent = parent[label]
            root, parent_weight = find(old_parent)
            weight[label] = (weight[label][0] + parent_weight[0],
                             weight[label][1] + parent_weight[1])
            parent[label] = root
        return parent[label], weight[label]

    def join(name, origin, delta):
        name_root, name_offset = find(name)
        origin_root, origin_offset = find(origin)
        if name_root == origin_root:
            actual = (name_offset[0] - origin_offset[0],
                      name_offset[1] - origin_offset[1])
            if actual != delta:
                raise ValueError(f"Inconsistent offset rule for {name}")
            return
        parent[name_root] = origin_root
        weight[name_root] = (delta[0] + origin_offset[0] - name_offset[0],
                             delta[1] + origin_offset[1] - name_offset[1])

    for rule in rules:
        if rule[0] == "offset":
            _, name, origin, delta = rule
            join(name, origin, delta)

    roots = {label: find(label)[0] for label in labels}
    adjacency = {root: set() for root in roots.values()}
    for rule in rules:
        if rule[0] == "between":
            _, name, left, right = rule
            related = {roots[name], roots[left], roots[right]}
            for root in related:
                adjacency[root].update(related)

    target_root = roots[target]
    component = {target_root}
    pending = [target_root]
    while pending:
        for neighbor in adjacency[pending.pop()] - component:
            component.add(neighbor)
            pending.append(neighbor)

    variables = sorted(component)
    variable_order = {name: index for index, name in enumerate(variables)}

    def solve_dimension(dimension):
        pivots = {}

        def add_equation(coefficients, rhs):
            row = {name: Fraction(value) for name, value in coefficients.items() if value}
            row[None] = Fraction(rhs)
            while True:
                columns = [name for name in row if name is not None and row[name]]
                if not columns:
                    if row.get(None, 0):
                        raise ValueError("Inconsistent coordinate instructions")
                    return
                pivot = min(columns, key=variable_order.__getitem__)
                if pivot not in pivots:
                    scale = row[pivot]
                    pivots[pivot] = {key: value / scale for key, value in row.items()}
                    return
                factor = row[pivot]
                for key, value in pivots[pivot].items():
                    row[key] = row.get(key, Fraction(0)) - factor * value
                    if not row[key]:
                        del row[key]

        for rule in rules:
            if rule[0] == "at":
                _, name, point = rule
                root, offset = find(name)
                if root in component:
                    add_equation({root: 1}, point[dimension] - offset[dimension])
            elif rule[0] == "between":
                _, name, left, right = rule
                nroot, noffset = find(name)
                lroot, loffset = find(left)
                rroot, roffset = find(right)
                if nroot not in component:
                    continue
                coeffs = {}
                for root, factor in ((nroot, 2), (lroot, -1), (rroot, -1)):
                    coeffs[root] = coeffs.get(root, 0) + factor
                rhs = (loffset[dimension] + roffset[dimension]
                       - 2 * noffset[dimension])
                add_equation(coeffs, rhs)

        # Back-substitute into expressions in the free variables. A target
        # coordinate is determined only if its expression has no free terms.
        expressions = {}
        for variable in reversed(variables):
            if variable not in pivots:
                expressions[variable] = (Fraction(0), {variable: Fraction(1)})
                continue
            row = pivots[variable]
            constant = row.get(None, Fraction(0))
            free_coefficients = {}
            for other, coefficient in row.items():
                if other is None or other == variable:
                    continue
                other_constant, other_free = expressions[other]
                constant -= coefficient * other_constant
                for free, free_coefficient in other_free.items():
                    free_coefficients[free] = (free_coefficients.get(free, Fraction(0))
                                               - coefficient * free_coefficient)
                    if not free_coefficients[free]:
                        del free_coefficients[free]
            expressions[variable] = (constant, free_coefficients)

        value, free_terms = expressions[target_root]
        if free_terms:
            raise ValueError(f"Coordinate of {target} is underdetermined")
        return value

    root_x = solve_dimension(0)
    root_y = solve_dimension(1)
    offset = find(target)[1]
    result = (root_x + offset[0], root_y + offset[1])
    return tuple(int(value) if value.denominator == 1 else value for value in result)


def locate(text, target="SHOVEL"):
    """Propagate simple rules first, then solve any remaining cycles exactly."""
    rules = parse(text)
    points = {}

    def assign(name, point, source):
        point = tuple(map(Fraction, point))
        if name in points and points[name] != point:
            raise ValueError(f"Conflicting coordinates for {name}: {points[name]} vs {point} ({source})")
        if name not in points:
            points[name] = point
            return True
        return False

    for rule in rules:
        if rule[0] == "at":
            _, name, point = rule
            assign(name, point, rule)

    changed = True
    while changed:
        changed = False
        for rule in rules:
            kind = rule[0]
            if kind == "at":
                _, name, point = rule
                if name in points and points[name] != tuple(map(Fraction, point)):
                    raise ValueError(f"Conflicting fixed coordinate for {name}")
            elif kind == "offset":
                _, name, parent, delta = rule
                if parent in points:
                    changed |= assign(name, (points[parent][0] + delta[0], points[parent][1] + delta[1]), rule)
                elif name in points:
                    changed |= assign(parent, (points[name][0] - delta[0], points[name][1] - delta[1]), rule)
            else:
                _, name, left, right = rule
                known = [label in points for label in (name, left, right)]
                if sum(known) < 2:
                    continue
                if not known[0]:
                    p, q = points[left], points[right]
                    changed |= assign(name, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), rule)
                elif not known[1]:
                    p, q = points[name], points[right]
                    changed |= assign(left, (2 * p[0] - q[0], 2 * p[1] - q[1]), rule)
                elif not known[2]:
                    p, q = points[name], points[left]
                    changed |= assign(right, (2 * p[0] - q[0], 2 * p[1] - q[1]), rule)
                else:
                    expected = ((points[left][0] + points[right][0]) / 2,
                                (points[left][1] + points[right][1]) / 2)
                    if points[name] != expected:
                        raise ValueError(f"Conflicting midpoint for {name}: {rule}")

    if target in points:
        result = points[target]
        return tuple(int(value) if value.denominator == 1 else value for value in result)
    return solve_linear_target(rules, target)


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("inputs/day07/puzzle_input.txt")
    target = sys.argv[2] if len(sys.argv) > 2 else "SHOVEL"
    print(*locate(path.read_text(), target), sep=",")


if __name__ == "__main__":
    main()
