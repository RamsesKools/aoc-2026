import random
from pathlib import Path

SHAPES = {"|": "UD", "-": "LR", "F": "DR", "7": "DL", "L": "UR", "J": "UL"}
COST = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
DIRS = {"U": (-1, 0, "D"), "D": (1, 0, "U"), "L": (0, -1, "R"), "R": (0, 1, "L")}


def deduce(text):
    """Propagate constraints until nothing changes; return the candidates per trace."""
    grid = text.split()
    cand = {
        (r, c): set(SHAPES) if ch == "." else {ch}
        for r, row in enumerate(grid)
        for c, ch in enumerate(row)
        if ch != "#"
    }
    changed = True
    while changed:
        changed = False
        for (r, c), options in cand.items():
            for d, (dr, dc, back) in DIRS.items():
                other = cand.get((r + dr, c + dc))
                # which connection states (True/False) can the neighbour offer?
                states = {False} if other is None else {back in SHAPES[s] for s in other}
                keep = {s for s in options if (d in SHAPES[s]) in states}
                if keep != options:
                    options = cand[r, c] = keep
                    changed = True
            assert options, f"contradiction at {r},{c}"
    return cand


def part1(text):
    return sum(
        COST[next(iter(o))] * (1 + r + 1000 * c)
        for (r, c), o in deduce(text).items()
        if len(o) == 1
    )


ON, OFF, UNKNOWN = 1, 0, -1


def part2(text):
    """Find every single-loop repair (stopping at two) and return (total, count)."""
    cand = deduce(text)
    cells = list(cand)
    index = {v: i for i, v in enumerate(cells)}
    n = len(cells)
    ends, start, inc = [], [], [[] for _ in range(n)]
    for (r, c), options in cand.items():
        for d, other in (("D", (r + 1, c)), ("R", (r, c + 1))):
            if other in cand:
                states = {d in SHAPES[s] for s in options}
                a, b = index[r, c], index[other]
                inc[a].append(len(ends))
                inc[b].append(len(ends))
                ends.append((a, b))
                start.append(UNKNOWN if len(states) == 2 else int(states.pop()))
    rng = random.Random(1)

    def degrees(state, queue):
        while queue:
            v = queue.pop()
            on = unknown = 0
            for e in inc[v]:
                on += state[e] == ON
                unknown += state[e] == UNKNOWN
            if on > 2 or on + unknown < 2:
                return False
            if unknown and (on == 2 or on + unknown == 2):
                value = OFF if on == 2 else ON
                for e in inc[v]:
                    if state[e] == UNKNOWN:
                        state[e] = value
                        queue.extend(ends[e])
        return True

    def subloops(state):
        """Switch off edges closing a short loop. None means contradiction."""
        parent = list(range(n))
        size = [1] * n

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        closed = []
        for e, (a, b) in enumerate(ends):
            if state[e] == ON:
                a, b = find(a), find(b)
                if a == b:
                    closed.append(a)
                else:
                    parent[a] = b
                    size[b] += size[a]
        if any(size[find(x)] < n for x in closed):
            return None
        changed = []
        for e, (a, b) in enumerate(ends):
            if state[e] == UNKNOWN:
                root = find(a)
                if root == find(b) and size[root] < n:
                    state[e] = OFF
                    changed.extend((a, b))
        return changed

    def cuts(state):
        """A loop needs a 2-edge-connected graph, and uses both edges of a 2-cut.

        Edges get random cycle-space labels: label 0 is a bridge, and two edges
        with equal labels form a 2-cut. None means contradiction.
        """
        seen = [False] * n
        used = [False] * len(ends)
        acc = [0] * n
        label = [0] * len(ends)
        seen[0] = True
        order, stack = [(0, -1, -1)], [(0, iter(inc[0]))]
        while stack:
            v, it = stack[-1]
            for e in it:
                if state[e] == OFF or used[e]:
                    continue
                used[e] = True
                a, b = ends[e]
                w = a + b - v
                if seen[w]:
                    x = label[e] = rng.getrandbits(64)
                    acc[v] ^= x
                    acc[w] ^= x
                else:
                    seen[w] = True
                    order.append((w, v, e))
                    stack.append((w, iter(inc[w])))
                    break
            else:
                stack.pop()
        if len(order) < n:
            return None
        for w, v, e in reversed(order[1:]):
            if not acc[w]:
                return None
            label[e] = acc[w]
            acc[v] ^= acc[w]
        groups = {}
        for e, x in enumerate(label):
            if state[e] != OFF:
                groups.setdefault(x, []).append(e)
        changed = []
        for group in groups.values():
            if len(group) > 1:
                for e in group:
                    if state[e] == UNKNOWN:
                        state[e] = ON
                        changed.extend(ends[e])
        return changed

    def propagate(state, queue):
        while True:
            if not degrees(state, queue):
                return False
            queue = subloops(state)
            if queue is None:
                return False
            if not queue:
                queue = cuts(state)
                if queue is None:
                    return False
                if not queue:
                    return True

    solutions = []
    nodes = 0
    stack = [(start, list(range(n)))]
    while stack and len(solutions) < 2:
        state, queue = stack.pop()
        nodes += 1
        if nodes % 100 == 0:
            print("nodes", nodes, "depth", len(stack), "unknown", state.count(UNKNOWN), flush=True)
        if not propagate(state, queue):
            continue
        if UNKNOWN not in state:
            solutions.append(state)
            print("solution found after", nodes, "nodes", flush=True)
            continue
        e = state.index(UNKNOWN)
        for value in (OFF, ON):
            child = state.copy()
            child[e] = value
            stack.append((child, list(ends[e])))

    assert solutions, "no single loop exists"
    state = solutions[0]
    total = 0
    for v, (r, c) in enumerate(cells):
        links = set()
        for e in inc[v]:
            if state[e] == ON:
                w = sum(ends[e]) - v
                dr, dc = cells[w][0] - r, cells[w][1] - c
                links.add(next(d for d, m in DIRS.items() if m[:2] == (dr, dc)))
        shape = next(s for s, d in SHAPES.items() if set(d) == links)
        assert shape in cand[r, c]
        total += COST[shape] * (1 + r + 1000 * c)
    return total, len(solutions)


def examples():
    doc = (Path(__file__).parents[1] / "part1.md").read_text()
    blocks = [b.split("```")[0].strip() for b in doc.split("```text\n")[1:]]
    # (input block, expected result block or None, expected total)
    for start, end, total in [(blocks[0], blocks[4], 290521), (blocks[5], None, 50104), (blocks[6], blocks[7], 1853455)]:
        got = part1(start)
        assert got == total, (got, total)
        if end:
            cand = deduce(start)
            for r, row in enumerate(end.split()):
                for c, ch in enumerate(row):
                    if ch != "#":
                        shown = next(iter(cand[r, c])) if len(cand[r, c]) == 1 else "."
                        assert shown == ch, (r, c, shown, ch)
    for start, total in [(blocks[0], 662985), (blocks[6], 2663193)]:
        got = part2(start)
        assert got[0] == total, (got, total)
    print("examples ok")


if __name__ == "__main__":
    examples()
    root = Path(__file__).parents[3]
    text = (root / "inputs/day09/puzzle_input.txt").read_text()
    grid = text.split()
    cand = deduce(text)
    print("size", len(grid), {len(r) for r in grid}, set(text) - {"\n"})
    print("traces", len(cand), "undetermined", sum(len(o) > 1 for o in cand.values()))
    print("part1", part1(text))
    print("part2, solutions", part2(text))
