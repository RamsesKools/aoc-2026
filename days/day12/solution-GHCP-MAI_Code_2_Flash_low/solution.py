import heapq
import re

EXPANSIONS = 8

text = open('inputs/day12/puzzle_input.txt').read()
parts = re.split(r'Room "([^"]+)":\n', text)
recursive = {}
mundane = {}
for i in range(1, len(parts), 2):
    name = parts[i]
    blocks = parts[i + 1].strip().split('\n\n')
    recursive[name] = tuple(line for line in blocks[0].splitlines() if line)
    mundane[name] = tuple(line for line in blocks[1].splitlines() if line)

base = 19
size = base ** (EXPANSIONS + 2)
# 19^10 width, 19^10 height

def cell(x, y):
    # The initial room is T. Each recursive expansion selects a child room;
    # the final 19x19 mundane tile supplies the wall/floor character.
    name = 'T'
    rx = x
    ry = y
    for _ in range(EXPANSIONS):
        div = base ** (EXPANSIONS - 1 - _)
        # Wait: digits are not resolved from the original coordinates this way.
        # This loop is replaced below by explicit digit extraction.
        break
    dx = x
    dy = y
    coords = []
    for level in range(EXPANSIONS + 1):
        scale = base ** (EXPANSIONS - level)
        coords.append((dx // scale, dy // scale))
        dx %= scale
        dy %= scale
    # The above coords are not directly meaningful; resolve each recursion level.
    rx = x
    ry = y
    name = 'T'
    for level in range(EXPANSIONS):
        scale = 1
        for _ in range(EXPANSIONS - level):
            scale *= base
        qi = rx // scale
        qj = ry // scale
        if qi == base:
            qi = base - 1
        if qj == base:
            qj = base - 1
        name = recursive[name][qj][qi]
        rx -= qi * scale
        ry -= qj * scale
    # Finally resolve the mundane tile.
    local_x = rx
    local_y = ry
    return mundane[name][local_y][local_x]

# Reimplement compact mapping using base-19 digits, with room-major blocks.
def room_at(x, y):
    name = 'T'
    rx, ry = x, y
    for depth in range(EXPANSIONS):
        scale = base ** (EXPANSIONS - depth)
        j = ry // scale
        i = rx // scale
        name = recursive[name][j][i]
        rx %= scale
        ry %= scale
    return name, rx, ry

def is_open(x, y):
    name, lx, ly = room_at(x, y)
    return mundane[name][ly][lx] == '.'

# Sanity: resolve 19x19 final positions for T and print dimensions.
print('size', size)

left = []
right = []
for y in range(size):
    pass
# Rather than enumerate trillions of rows, use A* on implicit grid.
start_nodes = []
# Each of the 19^9 rows is huge; find the opening in leftmost column by scanning
# coarse recursive boundary cannot enumerate, so A* starts unknown. Instead seed
# all opening cells by scanning final left column chunks impossible. Use room block
# expansion on the left boundary recursively to enumerate mundane openings.
def boundary_openings(side):
    out = set()

    def walk(name, x, y, depth):
        if depth == EXPANSIONS:
            art = mundane[name]
            for k in range(base):
                yy = y + k
                xx = x + (0 if side == 'left' else base - 1)
                if side == 'left':
                    if art[k][0] == '.': out.add((xx, yy))
                else:
                    if art[k][-1] == '.': out.add((xx, yy))
            return
        grid = recursive[name]
        if side == 'left':
            for j in range(base):
                child = grid[j][0]
                child_scale = base ** (EXPANSIONS - depth)
                walk(child, x, y + j * child_scale, depth + 1)
        else:
            for j in range(base):
                child = grid[j][-1]
                child_scale = base ** (EXPANSIONS - depth)
                walk(child, x + (base - 1) * child_scale, y + j * child_scale, depth + 1)

    block_scale = base ** (EXPANSIONS + 1)
    walk('T', 0, 0, 0)
    return out

starts = boundary_openings('left')
targets = boundary_openings('right')
print('boundary sizes', len(starts), len(targets), 'start sample', list(starts)[:3])

# A* with a single target set not fixed. Use heuristic to right edge.
def heuristic(x, y):
    return size - 1 - x

pq = []
dist = {}
for s in starts:
    d = 0
    dist[s] = d
    heapq.heappush(pq, (d + heuristic(*s), d, s))

answer = None
while pq:
    f, d, p = heapq.heappop(pq)
    if dist.get(p) != d:
        continue
    x, y = p
    if p in targets:
        answer = d
        break
    for nx, ny in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
        if 0 <= nx < size and 0 <= ny < size and is_open(nx, ny):
            nd = d + 1
            if nd < dist.get((nx, ny), 10**100):
                dist[(nx, ny)] = nd
                heapq.heappush(pq, (nd + heuristic(nx, ny), nd, (nx, ny)))

print(answer)
