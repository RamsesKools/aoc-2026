from collections import deque
from pathlib import Path

DIRECTIONS = ((-1, 0), (0, 1), (1, 0), (0, -1))
MASKS = dict(zip('|-F7LJ', (5, 10, 6, 12, 3, 9)))
COSTS = dict(zip(MASKS.values(), (2, 3, 5, 7, 11, 13)))
COSTS[0] = 0


def repair(text):
    domains = {
        (r, c): set(MASKS.values()) if tile == '.' else {MASKS.get(tile, 0)}
        for r, row in enumerate(text.splitlines())
        for c, tile in enumerate(row)
    }
    return propagate(domains, domains)


def propagate(domains, changed):
    pending = deque(changed)
    if changed is not domains:
        pending.extend((r + dr, c + dc) for r, c in changed
                       for dr, dc in DIRECTIONS if (r + dr, c + dc) in domains)
    while pending:
        r, c = cell = pending.popleft()
        allowed = domains[cell]
        for i, (dr, dc) in enumerate(DIRECTIONS):
            neighbor = domains.get((r + dr, c + dc), {0})
            states = {bool(mask & (1 << ((i + 2) % 4))) for mask in neighbor}
            allowed = {mask for mask in allowed if bool(mask & (1 << i)) in states}
        if not allowed:
            return None
        if allowed != domains[cell]:
            domains[cell] = allowed
            pending.extend((r + dr, c + dc) for dr, dc in DIRECTIONS
                           if (r + dr, c + dc) in domains)
    return domains


def part1(text):
    return sum(COSTS[next(iter(allowed))] * (1 + r + 1000 * c)
               for (r, c), allowed in repair(text).items() if len(allowed) == 1)

def close_loop(domains):
    cells = [cell for cell, masks in domains.items() if masks != {0}]
    total = len(cells)
    while True:
        parent = {cell: cell for cell in cells}
        sizes = dict.fromkeys(cells, 1)

        def root(cell):
            while cell != parent[cell]:
                parent[cell] = parent[parent[cell]]
                cell = parent[cell]
            return cell

        optional = []
        for r, c in cells:
            cell = r, c
            masks = domains[cell]
            for bit, neighbor in ((2, (r, c + 1)), (4, (r + 1, c))):
                if all(mask & bit for mask in masks):
                    a, b = root(cell), root(neighbor)
                    if a == b:
                        if sizes[a] != total:
                            return None
                    else:
                        if sizes[a] < sizes[b]:
                            a, b = b, a
                        parent[b] = a
                        sizes[a] += sizes[b]
                elif any(mask & bit for mask in masks):
                    optional.append((cell, neighbor, bit))

        changed = set()
        cuts = {root(cell): [] for cell in cells}
        decisions = []
        for cell, neighbor, bit in optional:
            a, b = root(cell), root(neighbor)
            if a != b:
                cuts[a].append((cell, neighbor, bit))
                cuts[b].append((cell, neighbor, bit))
            elif sizes[a] != total:
                decisions.append((cell, neighbor, bit, False))
        if len(cuts) > 1:
            for edges in cuts.values():
                if len(edges) < 2:
                    return None
                if len(edges) == 2:
                    decisions.extend((*edge, True) for edge in edges)
        for cell, neighbor, bit, required in decisions:
            opposite = 8 if bit == 2 else 1
            for endpoint, flag in ((cell, bit), (neighbor, opposite)):
                allowed = {mask for mask in domains[endpoint] if bool(mask & flag) == required}
                if not allowed:
                    return None
                if allowed != domains[endpoint]:
                    domains[endpoint] = allowed
                    changed.add(endpoint)
        if not changed:
            return domains
        if propagate(domains, changed) is None:
            return None


def solve_loop(initial):
    stack = [(initial, None, None)]
    while stack:
        domains, cell, mask = stack.pop()
        if cell is not None:
            domains = domains.copy()
            domains[cell] = {mask}
            if propagate(domains, [cell]) is None:
                continue
        domains = close_loop(domains)
        if domains is None:
            continue
        cell = min((cell for cell in domains if len(domains[cell]) > 1),
                   key=lambda cell: len(domains[cell]), default=None)
        if cell is None:
            return domains
        stack.extend((domains, cell, mask) for mask in sorted(domains[cell], reverse=True))
    raise ValueError("No single circuit exists")


def part2(text):
    domains = solve_loop(repair(text))
    return sum(COSTS[next(iter(masks))] * (1 + r + 1000 * c)
               for (r, c), masks in domains.items())


if __name__ == '__main__':
    text = Path('inputs/day09/puzzle_input.txt').read_text()
    print(part1(text))
    print(part2(text))
