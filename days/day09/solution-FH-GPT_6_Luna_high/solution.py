from collections import deque
from pathlib import Path

# Direction bit order: north, east, south, west.
SHAPES = {
    "|": (1, 0, 1, 0),
    "-": (0, 1, 0, 1),
    "F": (0, 1, 1, 0),
    "7": (0, 0, 1, 1),
    "L": (1, 1, 0, 0),
    "J": (1, 0, 0, 1),
}
BITS = {glyph: sum(bit << i for i, bit in enumerate(edges)) for glyph, edges in SHAPES.items()}
WEIGHTS = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
OFFSETS = [(-1, 0), (0, 1), (1, 0), (0, -1)]
OPPOSITE = [2, 3, 0, 1]
ALL = frozenset(BITS.values())


def solve(rows):
    height, width = len(rows), len(rows[0])
    if any(len(row) != width for row in rows):
        raise ValueError("Board rows must have equal width")

    domains = {}
    for r, row in enumerate(rows):
        for c, glyph in enumerate(row):
            if glyph == "#":
                continue
            if glyph == ".":
                domains[r, c] = set(ALL)
            elif glyph in BITS:
                domains[r, c] = {BITS[glyph]}
            else:
                raise ValueError(f"Unknown tile: {glyph}")

    # Remove shapes that point off-board or into an obstruction, then enforce
    # reciprocal connections on every neighboring pair until stable.
    queue = deque()
    for (r, c) in domains:
        for d, (dr, dc) in enumerate(OFFSETS):
            nr, nc = r + dr, c + dc
            if not (0 <= nr < height and 0 <= nc < width) or (nr, nc) not in domains:
                domains[r, c] = {shape for shape in domains[r, c] if not (shape >> d & 1)}
            else:
                queue.append(((r, c), d))

    while queue:
        (r, c), d = queue.popleft()
        nr, nc = r + OFFSETS[d][0], c + OFFSETS[d][1]
        if (nr, nc) not in domains:
            continue
        neighbor = domains[nr, nc]
        opposite = OPPOSITE[d]
        filtered = {shape for shape in domains[r, c]
                    if any(((shape >> d) & 1) == ((other >> opposite) & 1)
                           for other in neighbor)}
        if filtered != domains[r, c]:
            if not filtered:
                raise ValueError(f"No consistent shape at {(r, c)}")
            domains[r, c] = filtered
            for nd, (dr, dc) in enumerate(OFFSETS):
                other_pos = (r + dr, c + dc)
                if other_pos in domains:
                    queue.append((other_pos, OPPOSITE[nd]))

    total = 0
    determined = 0
    unresolved = 0
    for (r, c), domain in domains.items():
        if len(domain) != 1:
            unresolved += 1
            continue
        shape = next(iter(domain))
        glyph = next(g for g, bits in BITS.items() if bits == shape)
        total += WEIGHTS[glyph] * (1 + r + 1000 * c)
        determined += 1
    return total, determined, unresolved




def solve_part2(rows, node_limit=None):
    """Solve the repair with every trace on one connected circuit."""
    from collections import deque

    h, w = len(rows), len(rows[0])
    if any(len(row) != w for row in rows):
        raise ValueError("Board rows must have equal width")
    positions, index, original = [], {}, []
    for r, row in enumerate(rows):
        for c, glyph in enumerate(row):
            if glyph == "#":
                continue
            if glyph != "." and glyph not in BITS:
                raise ValueError(f"Unknown tile: {glyph}")
            index[r, c] = len(positions)
            positions.append((r, c))
            original.append(glyph)
    n = len(positions)
    glyphs = list(BITS)
    shape_bits = [BITS[g] for g in glyphs]
    shape_index = {BITS[g]: i for i, g in enumerate(glyphs)}
    full = (1 << len(glyphs)) - 1
    domains = [full if g == "." else 1 << shape_index[BITS[g]] for g in original]
    neigh = [[-1] * 4 for _ in range(n)]
    for i, (r, c) in enumerate(positions):
        for d, (dr, dc) in enumerate(OFFSETS):
            neigh[i][d] = index.get((r + dr, c + dc), -1)

    # support[d][mask] contains the shapes consistent with a neighbor's domain.
    support = [[0] * (1 << len(glyphs)) for _ in range(4)]
    for d in range(4):
        od = OPPOSITE[d]
        for mask in range(1, 1 << len(glyphs)):
            possible0 = possible1 = False
            for k, shape in enumerate(shape_bits):
                if mask >> k & 1:
                    if shape >> od & 1:
                        possible1 = True
                    else:
                        possible0 = True
            allowed = 0
            for k, shape in enumerate(shape_bits):
                if (shape >> d & 1 and possible1) or (not (shape >> d & 1) and possible0):
                    allowed |= 1 << k
            support[d][mask] = allowed

    # A connection can't leave the board or enter an obstruction.
    for i in range(n):
        for d in range(4):
            if neigh[i][d] < 0:
                domains[i] &= sum(1 << k for k, s in enumerate(shape_bits) if not (s >> d & 1))
        if not domains[i]:
            raise ValueError("No valid repair")

    edges = []
    for i in range(n):
        for d in (1, 2):
            j = neigh[i][d]
            if j >= 0:
                edges.append((i, d, j, OPPOSITE[d]))

    def propagate(queue, trail):
        while queue:
            i, d = queue.popleft()
            j = neigh[i][d]
            new_domain = domains[i] & support[d][domains[j]]
            if new_domain == domains[i]:
                continue
            if not new_domain:
                return False
            trail.append((i, domains[i]))
            domains[i] = new_domain
            for nd in range(4):
                other = neigh[i][nd]
                if other >= 0:
                    queue.append((other, OPPOSITE[nd]))
        return True

    def rollback(trail, mark=0):
        for i, old in reversed(trail[mark:]):
            domains[i] = old
        del trail[mark:]

    def global_ok():
        # Necessary tests for a single cycle: possible graph is connected, and
        # forced paths cannot already form a separate cycle or a 1-edge cut.
        forced = [[] for _ in range(n)]
        possible = [[] for _ in range(n)]
        forced_degree = [0] * n
        for i, d, j, od in edges:
            di, dj = domains[i], domains[j]
            must_i = all(shape_bits[k] >> d & 1 for k in range(6) if di >> k & 1)
            must_j = all(shape_bits[k] >> od & 1 for k in range(6) if dj >> k & 1)
            may_i = any(shape_bits[k] >> d & 1 for k in range(6) if di >> k & 1)
            may_j = any(shape_bits[k] >> od & 1 for k in range(6) if dj >> k & 1)
            if may_i and may_j:
                possible[i].append(j)
                possible[j].append(i)
            if must_i and must_j:
                forced[i].append(j)
                forced[j].append(i)
                forced_degree[i] += 1
                forced_degree[j] += 1
        if any(len(possible[i]) < 2 for i in range(n)):
            return False
        seen = bytearray(n)
        stack = [0]
        seen[0] = 1
        while stack:
            v = stack.pop()
            for u in possible[v]:
                if not seen[u]:
                    seen[u] = 1
                    stack.append(u)
        if not all(seen):
            return False
        component = [-1] * n
        component_sizes = []
        for start in range(n):
            if component[start] >= 0:
                continue
            cid = len(component_sizes)
            stack = [start]
            component[start] = cid
            size = 0
            while stack:
                v = stack.pop()
                size += 1
                for u in forced[v]:
                    if component[u] < 0:
                        component[u] = cid
                        stack.append(u)
            component_sizes.append(size)
        for cid, size in enumerate(component_sizes):
            if size == n:
                continue
            cut = 0
            closed = True
            for v in range(n):
                if component[v] == cid:
                    if forced_degree[v] != 2:
                        closed = False
                    cut += sum(1 for u in possible[v] if component[u] != cid)
            if cut < 2 or closed:
                return False
        return True

    initial_trail = []
    q = deque((i, d) for i in range(n) for d in range(4) if neigh[i][d] >= 0)
    if not propagate(q, initial_trail) or not global_ok():
        rollback(initial_trail)
        raise ValueError("No valid single-loop repair")
    root = domains.copy()
    nodes = 0
    answer = None

    def dfs():
        nonlocal nodes, answer
        nodes += 1
        if node_limit is not None and nodes > node_limit:
            raise TimeoutError(f"Search exceeded {node_limit} nodes")
        best, best_key = -1, None
        for i, dom in enumerate(domains):
            size = dom.bit_count()
            if size <= 1:
                continue
            active_neighbors = sum(1 for j in neigh[i] if j >= 0 and domains[j].bit_count() > 1)
            key = (size, -active_neighbors)
            if best_key is None or key < best_key:
                best, best_key = i, key
        if best < 0:
            answer = domains.copy()
            return True
        options = [k for k in range(6) if domains[best] >> k & 1]
        # Favor joining distinct forced paths rather than closing a subtour.
        def score(k):
            return sum(1 for d in range(4)
                       if shape_bits[k] >> d & 1 and neigh[best][d] >= 0
                       and all(shape_bits[q] >> OPPOSITE[d] & 1
                               for q in range(6) if domains[neigh[best][d]] >> q & 1))
        options.sort(key=score, reverse=True)
        for k in options:
            mark = len(trail)
            trail.append((best, domains[best]))
            domains[best] = 1 << k
            q = deque((neigh[best][d], OPPOSITE[d]) for d in range(4) if neigh[best][d] >= 0)
            if propagate(q, trail) and global_ok() and dfs():
                return True
            rollback(trail, mark)
        return False

    trail = []
    try:
        found = dfs()
    except TimeoutError:
        domains[:] = root
        raise
    if not found or answer is None:
        domains[:] = root
        raise ValueError("No valid single-loop repair")
    total = 0
    repaired = []
    for (r, c), dom in zip(positions, answer):
        glyph = glyphs[dom.bit_length() - 1]
        total += WEIGHTS[glyph] * (1 + r + 1000 * c)
        repaired.append((r, c, glyph))
    return total, repaired, nodes


def main():
    path = Path(__file__).resolve().parents[3] / "inputs/day09/puzzle_input.txt"
    rows = path.read_text().splitlines()
    total, _, nodes = solve_part2(rows)
    print(total)
    print(f"search nodes: {nodes}")


if __name__ == "__main__":
    main()
