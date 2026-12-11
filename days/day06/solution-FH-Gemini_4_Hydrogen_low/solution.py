from collections import defaultdict, deque
import math
from pathlib import Path


def parse_input(text: str) -> dict[int, set[int]]:
    adj: dict[int, set[int]] = defaultdict(set)
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        left, right = line.split("-")
        u = int(left)
        for v_str in right.split(","):
            v = int(v_str)
            adj[u].add(v)
            adj[v].add(u)
    return adj


def bfs_distances(adj: dict[int, set[int]], start: int) -> dict[int, int]:
    dist = {start: 0}
    q = deque([start])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


def solve_part1(text: str) -> int:
    adj = parse_input(text)
    total_nodes = len(adj)
    n = math.isqrt(total_nodes)
    assert n * n == total_nodes, f"Expected square grid, got {total_nodes} nodes"
    assert n % 2 == 1, f"Expected odd grid size, got {n}"

    corners = [u for u, nbrs in adj.items() if len(nbrs) == 2]
    assert len(corners) == 4, f"Expected 4 corners, got {len(corners)}"

    target_dist = n - 1
    candidates = set(adj.keys())
    for c in corners:
        dists = bfs_distances(adj, c)
        candidates &= {u for u, d in dists.items() if d == target_dist}

    assert len(candidates) == 1, f"Expected 1 center, got {candidates}"
    return next(iter(candidates))


def embed_grid(adj: dict[int, set[int]]) -> dict[int, tuple[int, int]]:
    n = math.isqrt(len(adj))
    corners = [u for u, nbrs in adj.items() if len(nbrs) == 2]
    c0 = corners[0]
    n1, n2 = sorted(adj[c0])

    grid = [[0] * n for _ in range(n)]
    placed: set[int] = set()

    grid[0][0] = c0
    grid[0][1] = n1
    grid[1][0] = n2
    placed.update([c0, n1, n2])

    for c in range(2, n):
        prev = grid[0][c - 1]
        cands = [u for u in adj[prev] if u not in placed and len(adj[u]) <= 3]
        assert len(cands) == 1
        grid[0][c] = cands[0]
        placed.add(cands[0])

    for r in range(2, n):
        prev = grid[r - 1][0]
        cands = [u for u in adj[prev] if u not in placed and len(adj[u]) <= 3]
        assert len(cands) == 1
        grid[r][0] = cands[0]
        placed.add(cands[0])

    for r in range(1, n):
        for c in range(1, n):
            up = grid[r - 1][c]
            left = grid[r][c - 1]
            cands = [u for u in (adj[up] & adj[left]) if u not in placed]
            assert len(cands) == 1
            grid[r][c] = cands[0]
            placed.add(cands[0])

    pos: dict[int, tuple[int, int]] = {}
    for r in range(n):
        for c in range(n):
            pos[grid[r][c]] = (r, c)
    return pos


def solve_part2(
    text: str,
    targets: dict[int, tuple[int, int]],
    query_id: int,
) -> str:
    adj = parse_input(text)
    pos = embed_grid(adj)

    transforms = [
        lambda r, c: (r, c),
        lambda r, c: (r, -c),
        lambda r, c: (-r, c),
        lambda r, c: (-r, -c),
        lambda r, c: (c, r),
        lambda r, c: (c, -r),
        lambda r, c: (-c, r),
        lambda r, c: (-c, -r),
    ]

    ref_id = 1
    ref_tx, ref_ty = targets[ref_id]
    r0, c0 = pos[ref_id]

    for t in transforms:
        tr0, tc0 = t(r0, c0)
        dx = ref_tx - tr0
        dy = ref_ty - tc0
        if all(
            (t(*pos[k])[0] + dx, t(*pos[k])[1] + dy) == v
            for k, v in targets.items()
        ):
            qr, qc = t(*pos[query_id])
            return f"{qr + dx},{qc + dy}"

    raise ValueError("No matching orientation found")


def main() -> None:
    example = """
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""
    assert solve_part1(example) == 6
    assert solve_part2(example, {1: (11, 20), 2: (10, 22), 3: (12, 20)}, 7) == "12,22"

    input_path = Path("inputs/day06/puzzle_input.txt")
    text = input_path.read_text()
    print("Part 1:", solve_part1(text))
    print(
        "Part 2:",
        solve_part2(text, {1: (47, 30), 2: (29, 59), 3: (56, 35)}, 2026),
    )


if __name__ == "__main__":
    main()
