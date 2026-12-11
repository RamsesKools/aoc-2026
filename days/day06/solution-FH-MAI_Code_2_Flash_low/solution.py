from collections import deque


def solve(path: str, targets=None):
    adj = {}
    for raw in open(path):
        line = raw.strip()
        if not line:
            continue
        a, rest = line.split("-", 1)
        a = int(a)
        neighbors = [int(x) for x in rest.split(",")]
        adj.setdefault(a, set()).update(neighbors)
        for b in neighbors:
            adj.setdefault(b, set()).add(a)

    corners = [n for n, ns in adj.items() if len(ns) == 2]
    if len(corners) != 4:
        raise ValueError(f"expected 4 corners, found {len(corners)}")

    def distances(start):
        dist = {start: 0}
        queue = deque([start])
        while queue:
            n = queue.popleft()
            for b in adj[n]:
                if b not in dist:
                    dist[b] = dist[n] + 1
                    queue.append(b)
        return dist

    a = corners[0]
    da = distances(a)
    opposite = max((d, n) for n, d in da.items() if n in corners)[1]
    do = distances(opposite)
    side = da[opposite] // 2 + 1
    adjacent = [n for n in corners if n != a and n != opposite and da[n] == side - 1]
    if len(adjacent) != 2:
        raise ValueError("could not identify adjacent corners")

    b, c = adjacent
    db, dc = distances(b), distances(c)
    by_id = {}
    for n in adj:
        x_num = da[n] - db[n] + side - 1
        y_num = da[n] - dc[n] + side - 1
        if x_num % 2 or y_num % 2:
            raise ValueError("non-grid distances")
        x, y = x_num // 2, y_num // 2
        by_id[n] = (x, y)

    if len(set(by_id.values())) != len(adj):
        raise ValueError("coordinate reconstruction is not injective")
    if set(by_id.values()) != {(x, y) for x in range(side) for y in range(side)}:
        raise ValueError("reconstructed coordinates do not form a square grid")

    for n, (x, y) in by_id.items():
        expected = {(x2, y2) for x2, y2 in ((x-1,y),(x+1,y),(x,y-1),(x,y+1))
                    if 0 <= x2 < side and 0 <= y2 < side}
        actual = {by_id[m] for m in adj[n]}
        if actual != expected:
            raise ValueError("reconstructed graph is not an orthogonal grid")

    targets = targets or {1: (47, 30), 2: (29, 59), 3: (56, 35)}
    source = {n: by_id[n] for n in targets}

    orientation = None
    for swap in (False, True):
        for sx in (-1, 1):
            for sy in (-1, 1):
                tx1, ty1 = (source[1][1], source[1][0]) if swap else source[1]
                origin = (targets[1][0] - sx * tx1,
                          targets[1][1] - sy * ty1)

                def map_point(point):
                    x, y = (point[1], point[0]) if swap else point
                    return sx * x + origin[0], sy * y + origin[1]

                if all(map_point(source[n]) == target for n, target in targets.items()):
                    orientation = map_point
                    break
            if orientation:
                break
        if orientation:
            break
    if orientation is None:
        raise ValueError("no orientation matches lights 1, 2, and 3")

    if 2026 in by_id:
        return orientation(by_id[2026])
    return orientation(by_id[7])


if __name__ == "__main__":
    result = solve("inputs/day06/puzzle_input.txt")
    print(f"{result[0]},{result[1]}")
