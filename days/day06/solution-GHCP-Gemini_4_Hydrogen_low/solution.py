from collections import defaultdict, deque
from pathlib import Path


def parse_graph(text: str) -> dict[int, set[int]]:
    adj: dict[int, set[int]] = defaultdict(set)
    for line in text.strip().splitlines():
        if not line.strip():
            continue
        left, right = line.split("-")
        u = int(left.strip())
        for v_str in right.split(","):
            v = int(v_str.strip())
            adj[u].add(v)
            adj[v].add(u)
    return adj


def bfs(adj: dict[int, set[int]], start: int) -> dict[int, int]:
    dist = {start: 0}
    q = deque([start])
    while q:
        u = q.popleft()
        d = dist[u]
        for v in adj[u]:
            if v not in dist:
                dist[v] = d + 1
                q.append(v)
    return dist


def solve_part1(text: str) -> int:
    adj = parse_graph(text)
    corners = [u for u, nbrs in adj.items() if len(nbrs) == 2]
    assert len(corners) == 4, f"Expected 4 corners, found {len(corners)}"

    dists = [bfs(adj, c) for c in corners]
    candidates = [
        u for u in adj if len({d[u] for d in dists}) == 1
    ]
    assert len(candidates) == 1, f"Expected 1 center, found {candidates}"
    return candidates[0]


def reconstruct_grid(adj: dict[int, set[int]]) -> dict[int, tuple[int, int]]:
    corners = [u for u, nbrs in adj.items() if len(nbrs) == 2]
    c0 = corners[0]
    n1, n2 = sorted(adj[c0])

    # Walk along the first edge from c0 -> n1
    coords: dict[int, tuple[int, int]] = {c0: (0, 0), n1: (1, 0)}
    grid: dict[tuple[int, int], int] = {(0, 0): c0, (1, 0): n1}

    curr = n1
    r = 1
    while len(adj[curr]) > 2:
        nxt = [v for v in adj[curr] if v not in coords and len(adj[v]) <= 3]
        assert len(nxt) == 1
        curr = nxt[0]
        r += 1
        coords[curr] = (r, 0)
        grid[(r, 0)] = curr

    n = r + 1

    # Walk along the first row from c0 -> n2
    coords[n2] = (0, 1)
    grid[(0, 1)] = n2
    curr = n2
    c = 1
    while len(adj[curr]) > 2:
        nxt = [v for v in adj[curr] if v not in coords and len(adj[v]) <= 3]
        assert len(nxt) == 1
        curr = nxt[0]
        c += 1
        coords[curr] = (0, c)
        grid[(0, c)] = curr

    assert c + 1 == n

    # Fill the rest of the grid
    for i in range(1, n):
        for j in range(1, n):
            up = grid[(i - 1, j)]
            left = grid[(i, j - 1)]
            common = (adj[up] & adj[left]) - set(coords.keys())
            assert len(common) == 1
            node = next(iter(common))
            coords[node] = (i, j)
            grid[(i, j)] = node

    return coords


def solve_part2(
    text: str,
    targets: dict[int, tuple[int, int]],
    query_id: int,
) -> tuple[int, int]:
    adj = parse_graph(text)
    coords = reconstruct_grid(adj)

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

    for tf in transforms:
        r1, c1 = tf(*coords[1])
        tx1, ty1 = targets[1]
        dx, dy = tx1 - r1, ty1 - c1

        if all(
            (tf(*coords[k])[0] + dx, tf(*coords[k])[1] + dy) == v
            for k, v in targets.items()
        ):
            qr, qc = tf(*coords[query_id])
            return (qr + dx, qc + dy)

    raise ValueError("No valid orientation found")


def main() -> None:
    example = """\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""
    ex_ans = solve_part1(example)
    assert ex_ans == 6, f"Example failed: got {ex_ans}, expected 6"
    print(f"Example Part 1: {ex_ans}")

    ex_ans2 = solve_part2(example, {1: (11, 20), 2: (10, 22), 3: (12, 20)}, 7)
    assert ex_ans2 == (12, 22), f"Example Part 2 failed: got {ex_ans2}, expected (12, 22)"
    print(f"Example Part 2: {ex_ans2[0]},{ex_ans2[1]}")

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day06" / "puzzle_input.txt"
    puzzle_text = input_path.read_text()
    ans1 = solve_part1(puzzle_text)
    print(f"Part 1: {ans1}")

    ans2 = solve_part2(puzzle_text, {1: (47, 30), 2: (29, 59), 3: (56, 35)}, 2026)
    print(f"Part 2: {ans2[0]},{ans2[1]}")


if __name__ == "__main__":
    main()
