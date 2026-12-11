from pathlib import Path

# Directions are north, east, south, west.
SHAPES = {
    '|': frozenset((0, 2)),
    '-': frozenset((1, 3)),
    'F': frozenset((1, 2)),
    '7': frozenset((2, 3)),
    'L': frozenset((0, 1)),
    'J': frozenset((0, 3)),
}
COST = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}
DELTAS = ((-1, 0), (0, 1), (1, 0), (0, -1))
OPPOSITE = (2, 3, 0, 1)


def repair(grid):
    h, w = len(grid), len(grid[0])
    domains = []
    for r, row in enumerate(grid):
        domains.append([])
        for c, tile in enumerate(row):
            domains[r].append({tile} if tile in SHAPES else ({None} if tile == '#' else set(SHAPES)))

    changed = True
    while changed:
        changed = False
        for r in range(h):
            for c in range(w):
                domain = domains[r][c]
                if domain == {None}:
                    continue
                for d, (dr, dc) in enumerate(DELTAS):
                    nr, nc = r + dr, c + dc
                    neighbor = domains[nr][nc] if 0 <= nr < h and 0 <= nc < w else {None}
                    keep = set()
                    for shape in domain:
                        connects = d in SHAPES[shape]
                        if any((other is not None and (OPPOSITE[d] in SHAPES[other]) == connects)
                               or (other is None and not connects) for other in neighbor):
                            keep.add(shape)
                    if keep != domain:
                        domains[r][c] = keep
                        changed = True
    total = 0
    for r in range(h):
        for c in range(w):
            if len(domains[r][c]) == 1 and None not in domains[r][c]:
                shape = next(iter(domains[r][c]))
                total += COST[shape] * (1 + r + 1000 * c)
    return total


def main():
    lines = Path('inputs/day09/puzzle_input.txt').read_text().splitlines()
    print(repair(lines))


if __name__ == '__main__':
    main()
