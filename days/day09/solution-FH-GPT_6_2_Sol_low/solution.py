from collections import deque
from pathlib import Path


DIRECTIONS = ((-1, 0), (0, 1), (1, 0), (0, -1))
MASKS = dict(zip('|-F7LJ', (5, 10, 6, 12, 3, 9)))
COSTS = dict(zip(MASKS.values(), (2, 3, 5, 7, 11, 13)))


def repair(text):
    domains = {}
    for r, row in enumerate(text.splitlines()):
        for c, tile in enumerate(row):
            if tile != '#':
                domains[r, c] = set(COSTS) if tile == '.' else {MASKS[tile]}
    propagate(domains, domains)
    return domains


def propagate(domains, changed):
    queue = deque(changed)
    while queue:
        r, c = pos = queue.popleft()
        old = domains[pos]
        allowed = old
        for i, (dr, dc) in enumerate(DIRECTIONS):
            neighbor = domains.get((r + dr, c + dc), {0})
            states = {bool(m & (1 << ((i + 2) % 4))) for m in neighbor}
            if len(states) == 1:
                allowed = {m for m in allowed if bool(m & (1 << i)) in states}
        if not allowed:
            raise ValueError(f'Inconsistent trace at {pos}')
        if allowed != old:
            domains[pos] = allowed
            queue.extend((r + dr, c + dc) for dr, dc in DIRECTIONS
                         if (r + dr, c + dc) in domains)


def part1(text):
    return sum(COSTS[next(iter(options))] * (1 + r + 1000 * c)
               for (r, c), options in repair(text).items() if len(options) == 1)


def forced_components(domains):
    seen = set()
    for start in domains:
        if start in seen:
            continue
        seen.add(start)
        stack = [start]
        endpoints = []
        size = 0
        while stack:
            r, c = pos = stack.pop()
            size += 1
            degree = 0
            for i, (dr, dc) in enumerate(DIRECTIONS):
                if all(m & (1 << i) for m in domains[pos]):
                    degree += 1
                    neighbor = (r + dr, c + dc)
                    if neighbor not in seen:
                        seen.add(neighbor)
                        stack.append(neighbor)
            if degree == 1:
                endpoints.append(pos)
        yield size, endpoints


def complete(domains):
    while True:
        cuts = []
        for size, endpoints in forced_components(domains):
            if size == len(domains) and not endpoints:
                return domains
            if size > 1 and not endpoints:
                raise ValueError('Premature closed loop')
            if size < len(domains) and len(endpoints) == 2:
                (r, c), (rr, cc) = endpoints
                delta = (rr - r, cc - c)
                if size > 2 and delta in DIRECTIONS:
                    cuts.append(((r, c), (rr, cc), 1 << DIRECTIONS.index(delta)))
        changed = []
        for a, b, bit in cuts:
            allowed = {m for m in domains[a] if not m & bit}
            if not allowed:
                raise ValueError('Premature closed loop')
            if allowed != domains[a]:
                domains[a] = allowed
                changed.append(b)
        if not changed:
            break
        propagate(domains, changed)

    # If propagation stops, try each remaining shape at a constrained tile.
    r, c = pos = min((p for p in domains if len(domains[p]) > 1),
                     key=lambda p: len(domains[p]))
    for mask in sorted(domains[pos]):
        trial = domains.copy()
        trial[pos] = {mask}
        try:
            propagate(trial, [(r + dr, c + dc) for dr, dc in DIRECTIONS
                              if (r + dr, c + dc) in trial])
            return complete(trial)
        except ValueError:
            continue
    raise ValueError('No single-loop repair')


def part2(text):
    return sum(COSTS[next(iter(options))] * (1 + r + 1000 * c)
               for (r, c), options in complete(repair(text)).items())


if __name__ == '__main__':
    path = Path(__file__).resolve().parents[3] / 'inputs/day09/puzzle_input.txt'
    text = path.read_text()
    print(part1(text))
    print(part2(text))
