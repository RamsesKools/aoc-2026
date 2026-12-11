from collections import deque
from pathlib import Path

# Bits represent up, right, down, left respectively.
SHAPES = {'|': 0b0101, '-': 0b1010, 'F': 0b0110,
          '7': 0b1100, 'L': 0b0011, 'J': 0b1001}
COST = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}
DIRECTIONS = ((-1, 0), (0, 1), (1, 0), (0, -1))


def repair(text):
    grid = text.strip().splitlines()
    height, width = len(grid), len(grid[0])
    assert all(len(row) == width for row in grid)
    domains = {}
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            domains[r, c] = set(SHAPES.values()) if ch == '.' else {0 if ch == '#' else SHAPES[ch]}
    queue = deque(domains)
    queued = set(queue)
    while queue:
        r, c = queue.popleft()
        queued.remove((r, c))
        domain = domains[r, c]
        for d, (dr, dc) in enumerate(DIRECTIONS):
            neighbor = (r + dr, c + dc)
            other = domains.get(neighbor, {0})
            bit = 1 << d
            opposite = 1 << ((d + 2) % 4)
            domain = {shape for shape in domain
                      if any(bool(shape & bit) == bool(s & opposite) for s in other)}
        if not domain:
            raise ValueError(f'Inconsistent board at {(r, c)}')
        if domain != domains[r, c]:
            domains[r, c] = domain
            for dr, dc in DIRECTIONS:
                neighbor = (r + dr, c + dc)
                if neighbor in domains and neighbor not in queued:
                    queue.append(neighbor)
                    queued.add(neighbor)
    reverse = {value: key for key, value in SHAPES.items()}
    return [''.join('#' if grid[r][c] == '#' else
                    reverse[next(iter(domains[r, c]))] if len(domains[r, c]) == 1 else '.'
                    for c in range(width)) for r in range(height)]


def print_time(grid):
    return sum(COST.get(ch, 0) * (1 + r + 1000 * c)
               for r, row in enumerate(grid) for c, ch in enumerate(row))


def complete(text):
    grid = repair(text)
    cells = [(r, c) for r, row in enumerate(grid)
             for c, ch in enumerate(row) if ch != '#']
    indexes = {cell: i for i, cell in enumerate(cells)}
    edges = []
    adjacent = [[] for _ in cells]
    initial = []
    for i, (r, c) in enumerate(cells):
        for d in (1, 2):
            dr, dc = DIRECTIONS[d]
            j = indexes.get((r + dr, c + dc))
            if j is None:
                continue
            possible = []
            for ch, direction in ((grid[r][c], d), (grid[r + dr][c + dc], (d + 2) % 4)):
                if ch != '.':
                    possible.append(bool(SHAPES[ch] & (1 << direction)))
            if possible and any(v != possible[0] for v in possible):
                raise ValueError('Inconsistent fixed traces')
            state = int(possible[0]) if possible else -1
            e = len(edges)
            edges.append((i, j, d))
            adjacent[i].append(e)
            adjacent[j].append(e)
            initial.append(state)

    def solve(states):
        parent = list(range(len(cells)))
        size = [1] * len(cells)

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def join(a, b):
            a, b = find(a), find(b)
            if a == b:
                return size[a] == len(cells)
            if size[a] < size[b]:
                a, b = b, a
            parent[b] = a
            size[a] += size[b]
            return True

        for e, state in enumerate(states):
            if state == 1 and not join(*edges[e][:2]):
                return None
        queue = deque(range(len(cells)))
        while True:
            while queue:
                node = queue.popleft()
                ones = sum(states[e] == 1 for e in adjacent[node])
                unknown = [e for e in adjacent[node] if states[e] == -1]
                if ones > 2 or ones + len(unknown) < 2:
                    return None
                if ones == 2 or ones + len(unknown) == 2:
                    value = int(ones != 2)
                    for e in unknown:
                        a, b, _ = edges[e]
                        if value and not join(a, b):
                            return None
                        states[e] = value
                        queue.append(b if node == a else a)
            changed = False
            for e, (a, b, _) in enumerate(edges):
                if states[e] == -1 and find(a) == find(b) and size[find(a)] < len(cells):
                    states[e] = 0
                    queue.extend((a, b))
                    changed = True
            if not changed:
                break
        if -1 not in states:
            return states
        # Prefer a vertex with the fewest remaining choices.
        node = min((n for n in range(len(cells)) if any(states[e] == -1 for e in adjacent[n])),
                   key=lambda n: sum(states[e] == -1 for e in adjacent[n]))
        edge = next(e for e in adjacent[node] if states[e] == -1)
        for value in (1, 0):
            trial = states.copy()
            trial[edge] = value
            result = solve(trial)
            if result is not None:
                return result
        return None

    states = solve(initial)
    if states is None:
        raise ValueError('No single-loop solution')
    masks = [0] * len(cells)
    for state, (a, b, d) in zip(states, edges):
        if state == 1:
            masks[a] |= 1 << d
            masks[b] |= 1 << ((d + 2) % 4)
    reverse = {value: key for key, value in SHAPES.items()}
    result = [list(row) for row in grid]
    for (r, c), mask in zip(cells, masks):
        result[r][c] = reverse[mask]
    return [''.join(row) for row in result]


def main():
    text = Path('inputs/day09/puzzle_input.txt').read_text()
    print('Part 1:', print_time(repair(text)))
    print('Part 2:', print_time(complete(text)))


if __name__ == '__main__':
    main()
