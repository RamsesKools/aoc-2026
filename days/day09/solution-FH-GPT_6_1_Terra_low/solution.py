from collections import deque
from pathlib import Path

# Direction bits: north, east, south, west.
SHAPES = {'|': 5, '-': 10, 'F': 6, '7': 12, 'L': 3, 'J': 9}
COST = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}
DIRECTIONS = ((-1, 0), (0, 1), (1, 0), (0, -1))


def solve(text):
    grid = text.strip().splitlines()
    h, w = len(grid), len(grid[0])
    assert all(len(row) == w for row in grid)
    domains = {}
    for r, row in enumerate(grid):
        for c, tile in enumerate(row):
            domains[r, c] = ({0} if tile == '#' else
                             set(SHAPES.values()) if tile == '.' else {SHAPES[tile]})
    queue = deque(domains)
    while queue:
        r, c = queue.popleft()
        for d, (dr, dc) in enumerate(DIRECTIONS):
            nr, nc = r + dr, c + dc
            neighbor = domains.get((nr, nc), {0})
            allowed = {bool(mask & (1 << ((d + 2) % 4))) for mask in neighbor}
            old = domains[r, c]
            new = {mask for mask in old if bool(mask & (1 << d)) in allowed}
            if not new:
                raise ValueError(f'Inconsistent board at {(r, c)}')
            if new != old:
                domains[r, c] = new
                for ar, ac in DIRECTIONS:
                    if (r + ar, c + ac) in domains:
                        queue.append((r + ar, c + ac))
    by_mask = {v: k for k, v in SHAPES.items()}
    result = []
    total = 0
    for r in range(h):
        row = []
        for c in range(w):
            options = domains[r, c]
            tile = by_mask[next(iter(options))] if len(options) == 1 and 0 not in options else ('#' if options == {0} else '.')
            row.append(tile)
            if tile in COST:
                total += COST[tile] * (1 + r + 1000 * c)
        result.append(''.join(row))
    return total, '\n'.join(result)


def solve_loop(text):
    grid = text.strip().splitlines()
    h, w = len(grid), len(grid[0])
    cells = [(r, c) for r in range(h) for c in range(w) if grid[r][c] != '#']
    index = {p: i for i, p in enumerate(cells)}
    neighbors = [[index.get((r+dr, c+dc), -1) for dr, dc in DIRECTIONS] for r, c in cells]
    all_shapes = tuple(SHAPES.values())
    domains = [set(all_shapes) if grid[r][c] == '.' else {SHAPES[grid[r][c]]} for r, c in cells]
    n = len(cells)

    def propagate(domains):
        while True:
            queue = deque(range(n))
            inqueue = set(range(n))
            while queue:
                i = queue.popleft(); inqueue.discard(i)
                for d, j in enumerate(neighbors[i]):
                    other = domains[j] if j >= 0 else {0}
                    allowed = {bool(x & (1 << ((d+2)%4))) for x in other}
                    new = {x for x in domains[i] if bool(x & (1 << d)) in allowed}
                    if not new:
                        return False
                    if new != domains[i]:
                        domains[i] = new
                        for k in neighbors[i]:
                            if k >= 0 and k not in inqueue:
                                queue.append(k); inqueue.add(k)
            # Forced edges form paths; joining endpoints of a short path closes a loop.
            parent = list(range(n)); sizes = [1] * n
            def find(x):
                while parent[x] != x:
                    parent[x] = parent[parent[x]]
                    x = parent[x]
                return x
            for i in range(n):
                for d, j in enumerate(neighbors[i]):
                    if j > i and all(x & (1 << d) for x in domains[i]):
                        a, b = find(i), find(j)
                        if a == b:
                            if sizes[a] != n:
                                return False
                        else:
                            parent[b] = a; sizes[a] += sizes[b]
            changed = False
            for i in range(n):
                for d, j in enumerate(neighbors[i]):
                    if j <= i or find(i) != find(j) or sizes[find(i)] == n:
                        continue
                    if any(not x & (1 << d) for x in domains[i]):
                        new = {x for x in domains[i] if not x & (1 << d)}
                        if not new:
                            return False
                        if new != domains[i]:
                            domains[i] = new; changed = True
            if not changed:
                return True

    def search(domains):
        if not propagate(domains):
            return None
        ambiguous = [i for i in range(n) if len(domains[i]) > 1]
        if not ambiguous:
            return domains
        i = min(ambiguous, key=lambda x: len(domains[x]))
        for shape in sorted(domains[i]):
            copy = [s.copy() for s in domains]
            copy[i] = {shape}
            result = search(copy)
            if result is not None:
                return result
        return None
    result = search(domains)
    if result is None:
        raise ValueError('No single loop')
    by_mask = {v: k for k, v in SHAPES.items()}
    return sum(COST[by_mask[next(iter(result[i]))]] * (1+r+1000*c) for i, (r,c) in enumerate(cells))


if __name__ == '__main__':
    text = Path('inputs/day09/puzzle_input.txt').read_text()
    print('Part 1:', solve(text)[0])
    print('Part 2:', solve_loop(text))
