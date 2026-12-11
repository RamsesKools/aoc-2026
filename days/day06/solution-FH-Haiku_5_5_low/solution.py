import sys
from collections import defaultdict, deque
from pathlib import Path
import math


def parse(text):
    adj = defaultdict(set)
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        a, rest = line.split("-")
        a = int(a)
        adj[a]
        for b in rest.split(","):
            b = int(b)
            adj[a].add(b)
            adj[b].add(a)
    return adj


def bfs(adj, src):
    dist = {src: 0}
    q = deque([src])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


def middle(adj):
    n = len(adj)
    side = math.isqrt(n)
    assert side * side == n, f"node count {n} is not a square"
    assert side % 2 == 1, "grid side is even; no single middle"
    best = None
    for node in adj:
        d = bfs(adj, node)
        ecc = max(d.values())
        if best is None or ecc < best[0]:
            best = (ecc, node)
    return best[1], n, side


def main():
    if len(sys.argv) > 1:
        text = Path(sys.argv[1]).read_text()
    else:
        text = (Path(__file__).resolve().parents[3] / "inputs/day06/puzzle_input.txt").read_text()
    adj = parse(text)
    ans, n, side = middle(adj)
    print(f"nodes={n} side={side} answer={ans}")


if __name__ == "__main__":
    main()
