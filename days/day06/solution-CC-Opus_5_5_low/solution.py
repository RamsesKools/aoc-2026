import sys
from collections import defaultdict, deque


def parse(text):
    g = defaultdict(set)
    for line in text.split():
        a, rest = line.split("-")
        for b in rest.split(","):
            g[a].add(b)
            g[b].add(a)
    return g


def bfs(g, s):
    d = {s: 0}
    q = deque([s])
    while q:
        u = q.popleft()
        for v in g[u]:
            if v not in d:
                d[v] = d[u] + 1
                q.append(v)
    return d


def part1(text):
    g = parse(text)
    corners = [n for n in g if len(g[n]) == 2]
    assert len(corners) == 4
    ds = [bfs(g, c) for c in corners]
    mids = [n for n in g if len({d[n] for d in ds}) == 1]
    assert len(mids) == 1, mids
    return mids[0]


def layout(g):
    corners = [n for n in g if len(g[n]) == 2]
    a = corners[0]
    da = bfs(g, a)
    n = max(da.values()) // 2 + 1
    b = next(c for c in corners if da[c] == n - 1)
    db = bfs(g, b)
    pos = {}
    for v in g:
        c = (da[v] - db[v] + n - 1) // 2
        pos[v] = (da[v] - c, c)
    for u in g:
        for v in g[u]:
            assert abs(pos[u][0] - pos[v][0]) + abs(pos[u][1] - pos[v][1]) == 1
    return pos


def part2(text, anchors, target):
    pos = layout(parse(text))
    sols = set()
    for sx in (1, -1):
        for sy in (1, -1):
            for swap in (False, True):
                def f(p):
                    x, y = (p[1], p[0]) if swap else p
                    return (sx * x, sy * y)
                ox, oy = f(pos["1"])
                tx, ty = anchors["1"][0] - ox, anchors["1"][1] - oy
                def T(p):
                    x, y = f(p)
                    return (x + tx, y + ty)
                if all(T(pos[k]) == v for k, v in anchors.items()):
                    sols.add(T(pos[target]))
    assert len(sols) == 1, sols
    x, y = sols.pop()
    return f"{x},{y}"


EXAMPLE = "7-8\n6-9,8\n1-4,6\n5-7,6,2\n9-2,4\n3-1\n8-3\n"

if __name__ == "__main__":
    assert part1(EXAMPLE) == "6"
    path = sys.argv[1] if len(sys.argv) > 1 else "inputs/day06/puzzle_input.txt"
    assert part2(EXAMPLE, {"1": (11, 20), "2": (10, 22), "3": (12, 20)}, "7") == "12,22"
    text = open(path).read()
    print(part1(text))
    print(part2(text, {"1": (47, 30), "2": (29, 59), "3": (56, 35)}, "2026"))
