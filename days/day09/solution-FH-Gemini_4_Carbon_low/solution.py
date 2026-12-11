from collections import deque
from pathlib import Path

SHAPES = {
    "|": ((-1, 0), (1, 0)),
    "-": ((0, -1), (0, 1)),
    "F": ((1, 0), (0, 1)),
    "7": ((1, 0), (0, -1)),
    "L": ((-1, 0), (0, 1)),
    "J": ((-1, 0), (0, -1)),
}
REV_SHAPES = {frozenset(v): k for k, v in SHAPES.items()}
COST = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
DIRS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def local_deduce(grid_str: str) -> list[str]:
    lines = grid_str.strip().splitlines()
    R, C = len(lines), len(lines[0])

    h_edge: list[list[bool | None]] = [[None] * (C - 1) for _ in range(R)]
    v_edge: list[list[bool | None]] = [[None] * C for _ in range(R - 1)]

    def get_edge(r: int, c: int, dr: int, dc: int) -> bool | None:
        nr, nc = r + dr, c + dc
        if not (0 <= nr < R and 0 <= nc < C):
            return False
        if lines[r][c] == "#" or lines[nr][nc] == "#":
            return False
        if dr == 0:
            return h_edge[r][min(c, nc)]
        else:
            return v_edge[min(r, nr)][c]

    q: deque[tuple[int, int]] = deque()
    in_q = [[False] * C for _ in range(R)]

    def enqueue(r: int, c: int) -> None:
        if 0 <= r < R and 0 <= c < C and lines[r][c] != "#" and not in_q[r][c]:
            in_q[r][c] = True
            q.append((r, c))

    def set_edge(r: int, c: int, dr: int, dc: int, val: bool) -> None:
        nr, nc = r + dr, c + dc
        if not (0 <= nr < R and 0 <= nc < C):
            if val:
                raise ValueError("Cannot connect outside grid")
            return
        if lines[r][c] == "#" or lines[nr][nc] == "#":
            if val:
                raise ValueError("Cannot connect to obstruction")
            return
        if dr == 0:
            mc = min(c, nc)
            cur = h_edge[r][mc]
            if cur is not None:
                if cur != val:
                    raise ValueError(f"Edge conflict at h_edge[{r}][{mc}]")
                return
            h_edge[r][mc] = val
        else:
            mr = min(r, nr)
            cur = v_edge[mr][c]
            if cur is not None:
                if cur != val:
                    raise ValueError(f"Edge conflict at v_edge[{mr}][{c}]")
                return
            v_edge[mr][c] = val
        enqueue(r, c)
        enqueue(nr, nc)

    for r in range(R):
        for c in range(C):
            ch = lines[r][c]
            if ch == "#":
                continue
            if ch in SHAPES:
                req = set(SHAPES[ch])
                for dr, dc in DIRS:
                    set_edge(r, c, dr, dc, (dr, dc) in req)
            enqueue(r, c)

    while q:
        r, c = q.popleft()
        in_q[r][c] = False
        yes = 0
        unk = []
        for dr, dc in DIRS:
            st = get_edge(r, c, dr, dc)
            if st is True:
                yes += 1
            elif st is None:
                unk.append((dr, dc))
        if yes > 2 or yes + len(unk) < 2:
            raise ValueError(f"Invalid degree at ({r}, {c})")
        if unk:
            if yes == 2:
                for dr, dc in unk:
                    set_edge(r, c, dr, dc, False)
            elif yes + len(unk) == 2:
                for dr, dc in unk:
                    set_edge(r, c, dr, dc, True)

    out = []
    for r in range(R):
        row = []
        for c in range(C):
            if lines[r][c] == "#":
                row.append("#")
            else:
                dirs = [d for d in DIRS if get_edge(r, c, d[0], d[1]) is True]
                if len(dirs) == 2:
                    ch = REV_SHAPES[frozenset(dirs)]
                    if lines[r][c] != "." and lines[r][c] != ch:
                        raise ValueError("Mismatch with given tile")
                    row.append(ch)
                else:
                    row.append(".")
        out.append("".join(row))
    return out


def single_loop_deduce(grid_str: str) -> list[str]:
    lines = grid_str.strip().splitlines()
    R, C = len(lines), len(lines[0])
    total_nodes = sum(ch != "#" for row in lines for ch in row)

    edge_id: dict[tuple[int, int], int] = {}
    edges: list[tuple[int, int]] = []
    inc: list[list[int]] = [[] for _ in range(R * C)]
    for r in range(R):
        for c in range(C):
            if lines[r][c] == "#":
                continue
            u = r * C + c
            for dr, dc in ((0, 1), (1, 0)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < R and 0 <= nc < C and lines[nr][nc] != "#":
                    v = nr * C + nc
                    eid = len(edges)
                    edges.append((u, v))
                    edge_id[(u, v)] = eid
                    edge_id[(v, u)] = eid
                    inc[u].append(eid)
                    inc[v].append(eid)

    def propagate(
        state: list[bool | None],
        end: list[int],
        plen: list[int],
        q: deque[int],
    ) -> bool:
        def assign(eid: int, val: bool) -> bool:
            cur = state[eid]
            if cur is not None:
                return cur == val
            u, v = edges[eid]
            if val:
                yes_u = sum(state[e] is True for e in inc[u])
                yes_v = sum(state[e] is True for e in inc[v])
                if yes_u >= 2 or yes_v >= 2:
                    return False
                if end[u] == v:
                    if plen[u] < total_nodes:
                        return False
                    state[eid] = True
                else:
                    state[eid] = True
                    eu, ev = end[u], end[v]
                    new_len = plen[eu] + plen[ev]
                    end[eu] = ev
                    end[ev] = eu
                    plen[eu] = new_len
                    plen[ev] = new_len
                    if new_len < total_nodes and (eu, ev) in edge_id:
                        ceid = edge_id[(eu, ev)]
                        if state[ceid] is None:
                            if not assign(ceid, False):
                                return False
            else:
                state[eid] = False
            q.append(u)
            q.append(v)
            return True

        while q:
            u = q.popleft()
            for e in inc[u]:
                if state[e] is None:
                    a, b = edges[e]
                    if end[a] == b and plen[a] < total_nodes:
                        if not assign(e, False):
                            return False
            yes = 0
            unk = []
            for e in inc[u]:
                st = state[e]
                if st is True:
                    yes += 1
                elif st is None:
                    unk.append(e)
            if yes > 2 or yes + len(unk) < 2:
                return False
            if unk:
                if yes == 2:
                    for e in unk:
                        if not assign(e, False):
                            return False
                elif yes + len(unk) == 2:
                    for e in unk:
                        if not assign(e, True):
                            return False
        return True

    state: list[bool | None] = [None] * len(edges)
    end = list(range(R * C))
    plen = [1] * (R * C)
    q: deque[int] = deque()

    for r in range(R):
        for c in range(C):
            ch = lines[r][c]
            if ch == "#":
                continue
            u = r * C + c
            q.append(u)
            if ch in SHAPES:
                req = set(SHAPES[ch])
                for dr, dc in DIRS:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < R and 0 <= nc < C and lines[nr][nc] != "#":
                        v = nr * C + nc
                        eid = edge_id[(u, v)]
                        val = (dr, dc) in req
                        # Enqueue via initial propagation helper:
                        q_init = deque([u, v])
                        if val:
                            if state[eid] is False:
                                raise ValueError("Initial conflict")
                            if state[eid] is None:
                                if end[u] == v:
                                    if plen[u] < total_nodes:
                                        raise ValueError("Initial premature loop")
                                    state[eid] = True
                                else:
                                    state[eid] = True
                                    eu, ev = end[u], end[v]
                                    new_len = plen[eu] + plen[ev]
                                    end[eu] = ev
                                    end[ev] = eu
                                    plen[eu] = new_len
                                    plen[ev] = new_len
                        else:
                            if state[eid] is True:
                                raise ValueError("Initial conflict")
                            state[eid] = False
                        q.extend(q_init)

    if not propagate(state, end, plen, q):
        raise ValueError("Unsolvable initial board")

    def solve_bt(
        st: list[bool | None], en: list[int], pl: list[int]
    ) -> list[bool | None] | None:
        # Find an unknown edge incident to a node with degree 1 if possible
        chosen = None
        for eid, val in enumerate(st):
            if val is None:
                u, v = edges[eid]
                yu = sum(st[e] is True for e in inc[u])
                yv = sum(st[e] is True for e in inc[v])
                if yu == 1 or yv == 1:
                    chosen = eid
                    break
                if chosen is None:
                    chosen = eid
        if chosen is None:
            return st
        for branch in (True, False):
            st2 = st.copy()
            en2 = en.copy()
            pl2 = pl.copy()
            u, v = edges[chosen]
            q2: deque[int] = deque([u, v])
            ok = True
            if branch:
                if en2[u] == v:
                    if pl2[u] < total_nodes:
                        ok = False
                    else:
                        st2[chosen] = True
                else:
                    st2[chosen] = True
                    eu, ev = en2[u], en2[v]
                    nl = pl2[eu] + pl2[ev]
                    en2[eu] = ev
                    en2[ev] = eu
                    pl2[eu] = nl
                    pl2[ev] = nl
            else:
                st2[chosen] = False
            if ok and propagate(st2, en2, pl2, q2):
                res = solve_bt(st2, en2, pl2)
                if res is not None:
                    return res
        return None

    final_state = solve_bt(state, end, plen)
    if final_state is None:
        raise ValueError("No valid single-loop solution found")

    # Reconstruct and strictly verify single connected loop + given tiles
    out = []
    adj: dict[int, list[int]] = {}
    for r in range(R):
        row = []
        for c in range(C):
            if lines[r][c] == "#":
                row.append("#")
            else:
                u = r * C + c
                dirs = []
                nbrs = []
                for dr, dc in DIRS:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < R and 0 <= nc < C and lines[nr][nc] != "#":
                        v = nr * C + nc
                        if final_state[edge_id[(u, v)]] is True:
                            dirs.append((dr, dc))
                            nbrs.append(v)
                if len(dirs) != 2:
                    raise ValueError(f"Cell ({r}, {c}) has degree {len(dirs)}")
                ch = REV_SHAPES[frozenset(dirs)]
                if lines[r][c] != "." and lines[r][c] != ch:
                    raise ValueError(f"Cell ({r}, {c}) conflicts with input")
                row.append(ch)
                adj[u] = nbrs
        out.append("".join(row))

    # Verify single cycle visiting all non-# cells
    start = next(iter(adj))
    visited = set()
    cur = start
    prev = -1
    while cur not in visited:
        visited.add(cur)
        n0, n1 = adj[cur]
        nxt = n1 if n0 == prev else n0
        prev, cur = cur, nxt
    if cur != start or len(visited) != total_nodes:
        raise ValueError(f"Cycle visited {len(visited)} of {total_nodes} nodes")

    return out


def compute_print_time(lines: list[str]) -> int:
    total = 0
    for r, row in enumerate(lines):
        for c, ch in enumerate(row):
            if ch in COST:
                total += COST[ch] * (1 + r + 1000 * c)
    return total


def solve_part1(grid_str: str) -> int:
    return compute_print_time(local_deduce(grid_str))


def solve_part2(grid_str: str) -> int:
    return compute_print_time(single_loop_deduce(grid_str))


def _self_test() -> None:
    ex1 = "...#..\n......\nF...F.\nL..7..\n......\n...#.."
    ex2 = "F-7\n|#|\nL-J"
    ex3 = (
        "..........\n.|.F..|...\n..|....-..\n...L.F-..J\nL...#...-.\n"
        ".....-...|\n..7#L..|..\n|.........\n..||..-.-.\n.........."
    )
    assert solve_part1(ex1) == 290521
    assert solve_part1(ex2) == 50104
    assert solve_part1(ex3) == 1853455

    assert solve_part2(ex1) == 662985
    assert solve_part2(ex2) == 50104
    assert solve_part2(ex3) == 2663193


def main() -> None:
    _self_test()
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day09" / "puzzle_input.txt"
    puzzle_input = input_path.read_text()
    p1 = solve_part1(puzzle_input)
    p2 = solve_part2(puzzle_input)
    print(f"Part 1: {p1}")
    print(f"Part 2: {p2}")


if __name__ == "__main__":
    main()
