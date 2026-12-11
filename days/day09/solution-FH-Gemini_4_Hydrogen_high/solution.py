from collections import defaultdict, deque
from pathlib import Path

TILES = {
    "|": (1, 1, 0, 0),  # N, S, W, E
    "-": (0, 0, 1, 1),
    "F": (0, 1, 0, 1),
    "7": (0, 1, 1, 0),
    "L": (1, 0, 0, 1),
    "J": (1, 0, 1, 0),
}
BASE_TIME = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
DIRS = [(-1, 0, 0, 1), (1, 0, 1, 0), (0, -1, 2, 3), (0, 1, 3, 2)]


def propagate_local(lines: list[str]) -> list[list[set[str]]]:
    rows = len(lines)
    cols = len(lines[0])
    poss = [
        [
            {"#"}
            if lines[r][c] == "#"
            else (set(TILES.keys()) if lines[r][c] == "." else {lines[r][c]})
            for c in range(cols)
        ]
        for r in range(rows)
    ]

    q = deque((r, c) for r in range(rows) for c in range(cols) if poss[r][c] != {"#"})
    inq = set(q)

    while q:
        r, c = q.popleft()
        inq.discard((r, c))
        new_p = set()
        for t in poss[r][c]:
            tt = TILES[t]
            ok = True
            for dr, dc, md, od in DIRS:
                nr, nc = r + dr, c + dc
                if not (0 <= nr < rows and 0 <= nc < cols) or poss[nr][nc] == {"#"}:
                    if tt[md]:
                        ok = False
                        break
                elif not any(TILES[ot][od] == tt[md] for ot in poss[nr][nc]):
                    ok = False
                    break
            if ok:
                new_p.add(t)
        if not new_p:
            raise ValueError(f"Contradiction at ({r}, {c})")
        if new_p != poss[r][c]:
            poss[r][c] = new_p
            for dr, dc, _, _ in DIRS:
                nr, nc = r + dr, c + dc
                if (
                    0 <= nr < rows
                    and 0 <= nc < cols
                    and poss[nr][nc] != {"#"}
                    and (nr, nc) not in inq
                ):
                    q.append((nr, nc))
                    inq.add((nr, nc))
    return poss


def score_grid(grid: list[str]) -> int:
    total_time = 0
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch in BASE_TIME:
                total_time += BASE_TIME[ch] * (1 + r + 1000 * c)
    return total_time


def solve_part1(lines: list[str]) -> tuple[list[str], int]:
    poss = propagate_local(lines)
    out_grid = []
    for r, row in enumerate(poss):
        chars = []
        for s in row:
            if s == {"#"}:
                chars.append("#")
            elif len(s) == 1:
                chars.append(next(iter(s)))
            else:
                chars.append(".")
        out_grid.append("".join(chars))
    return out_grid, score_grid(out_grid)


def solve_part2(lines: list[str]) -> tuple[list[str], int]:
    rows = len(lines)
    cols = len(lines[0])
    poss = propagate_local(lines)

    comp_id = [[-1] * cols for _ in range(rows)]
    comps: list[list[tuple[int, int]]] = []
    for r in range(rows):
        for c in range(cols):
            if len(poss[r][c]) > 1 and comp_id[r][c] == -1:
                cid = len(comps)
                comp = []
                dq = deque([(r, c)])
                comp_id[r][c] = cid
                while dq:
                    cr, cc = dq.popleft()
                    comp.append((cr, cc))
                    for dr, dc, _, _ in DIRS:
                        nr, nc = cr + dr, cc + dc
                        if (
                            0 <= nr < rows
                            and 0 <= nc < cols
                            and len(poss[nr][nc]) > 1
                            and comp_id[nr][nc] == -1
                        ):
                            comp_id[nr][nc] = cid
                            dq.append((nr, nc))
                comps.append(comp)

    if comps:
        fixed_visited: set[tuple[int, int]] = set()
        comp_ports: list[list[tuple[int, int, int]]] = [[] for _ in comps]
        port_partner: dict[tuple[int, int], tuple[int, int]] = {}

        for r in range(rows):
            for c in range(cols):
                if (
                    len(poss[r][c]) == 1
                    and poss[r][c] != {"#"}
                    and (r, c) not in fixed_visited
                ):
                    dq = deque([(r, c)])
                    fixed_visited.add((r, c))
                    ends: list[tuple[int, tuple[int, int, int]]] = []
                    while dq:
                        cr, cc = dq.popleft()
                        tt = TILES[next(iter(poss[cr][cc]))]
                        for dr, dc, md, od in DIRS:
                            if tt[md]:
                                nr, nc = cr + dr, cc + dc
                                if len(poss[nr][nc]) == 1:
                                    if (nr, nc) not in fixed_visited:
                                        fixed_visited.add((nr, nc))
                                        dq.append((nr, nc))
                                else:
                                    cid = comp_id[nr][nc]
                                    ends.append((cid, (nr, nc, od)))
                    assert len(ends) == 2, f"Expected 2 open ends for fixed path, got {ends}"
                    (c1, k1), (c2, k2) = ends
                    if k1 not in comp_ports[c1]:
                        comp_ports[c1].append(k1)
                    i1 = comp_ports[c1].index(k1)
                    if k2 not in comp_ports[c2]:
                        comp_ports[c2].append(k2)
                    i2 = comp_ports[c2].index(k2)
                    port_partner[(c1, i1)] = (c2, i2)
                    port_partner[(c2, i2)] = (c1, i1)

        def get_matchings(cid: int):
            comp = comps[cid]
            comp_set = set(comp)
            ports = comp_ports[cid]
            port_idx = {p: i for i, p in enumerate(ports)}
            base_dom = {rc: set(poss[rc[0]][rc[1]]) for rc in comp}

            def prop_dom(dom, changed_nodes):
                q = deque(changed_nodes)
                inq = set(changed_nodes)
                while q:
                    r, c = q.popleft()
                    inq.discard((r, c))
                    new_p = set()
                    for t in dom[(r, c)]:
                        tt = TILES[t]
                        ok = True
                        for dr, dc, md, od in DIRS:
                            nr, nc = r + dr, c + dc
                            if (nr, nc) in dom:
                                if not any(TILES[ot][od] == tt[md] for ot in dom[(nr, nc)]):
                                    ok = False
                                    break
                            elif not (0 <= nr < rows and 0 <= nc < cols) or poss[nr][nc] == {"#"}:
                                if tt[md]:
                                    ok = False
                                    break
                            else:
                                ot = next(iter(poss[nr][nc]))
                                if TILES[ot][od] != tt[md]:
                                    ok = False
                                    break
                        if ok:
                            new_p.add(t)
                    if not new_p:
                        return False
                    if new_p != dom[(r, c)]:
                        dom[(r, c)] = new_p
                        for dr, dc, _, _ in DIRS:
                            nr, nc = r + dr, c + dc
                            if (nr, nc) in dom and (nr, nc) not in inq:
                                q.append((nr, nc))
                                inq.add((nr, nc))
                return True

            matching_to_sols = defaultdict(list)

            def dfs(dom):
                best = None
                for rc, d in dom.items():
                    if len(d) > 1:
                        if best is None or len(d) < len(dom[best]):
                            best = rc
                if best is None:
                    sol = {k: next(iter(v)) for k, v in dom.items()}
                    vis = set()
                    pairs = []
                    for rc in comp:
                        if rc not in vis:
                            dq = deque([rc])
                            vis.add(rc)
                            found_ports = []
                            while dq:
                                cr, cc = dq.popleft()
                                tt = TILES[sol[(cr, cc)]]
                                for dr, dc, md, _ in DIRS:
                                    if tt[md]:
                                        nr, nc = cr + dr, cc + dc
                                        if (nr, nc) not in comp_set:
                                            found_ports.append(port_idx[(cr, cc, md)])
                                        elif (nr, nc) not in vis:
                                            vis.add((nr, nc))
                                            dq.append((nr, nc))
                            if not found_ports:
                                return
                            a, b = sorted(found_ports)
                            pairs.append((a, b))
                    matching_to_sols[tuple(sorted(pairs))].append(sol)
                    return

                for t in sorted(dom[best]):
                    d2 = {k: set(v) for k, v in dom.items()}
                    d2[best] = {t}
                    nbrs = [best] + [
                        (best[0] + dr, best[1] + dc)
                        for dr, dc, _, _ in DIRS
                        if (best[0] + dr, best[1] + dc) in d2
                    ]
                    if prop_dom(d2, nbrs):
                        dfs(d2)

            dfs(base_dom)
            return matching_to_sols

        comp_matchings = [get_matchings(cid) for cid in range(len(comps))]
        allowed = [list(m2s.keys()) for m2s in comp_matchings]
        total_ports = sum(len(p) for p in comp_ports)

        while True:
            pruned = 0
            new_allowed = []
            for cid, mlist in enumerate(allowed):
                p_ext = {p: p for p in port_partner}
                sz_ext = {p: 1 for p in port_partner}

                def f_ext(x):
                    while p_ext[x] != x:
                        p_ext[x] = p_ext[p_ext[x]]
                        x = p_ext[x]
                    return x

                def u_ext(x, y):
                    rx, ry = f_ext(x), f_ext(y)
                    if rx != ry:
                        p_ext[rx] = ry
                        sz_ext[ry] += sz_ext[rx]

                for p1, p2 in port_partner.items():
                    if p1 < p2:
                        u_ext(p1, p2)
                for ocid, omlist in enumerate(allowed):
                    if ocid == cid:
                        continue
                    common = set(omlist[0])
                    for m in omlist[1:]:
                        common &= set(m)
                    for a, b in common:
                        u_ext((ocid, a), (ocid, b))

                kept = []
                for m in mlist:
                    local_p = {}
                    local_sz = {}

                    def f_loc(r):
                        while local_p.get(r, r) != r:
                            r = local_p[r]
                        return r

                    ok = True
                    for a, b in m:
                        ra = f_loc(f_ext((cid, a)))
                        rb = f_loc(f_ext((cid, b)))
                        if ra == rb:
                            if local_sz.get(ra, sz_ext[ra]) < total_ports:
                                ok = False
                                break
                        else:
                            sa = local_sz.get(ra, sz_ext[ra])
                            sb = local_sz.get(rb, sz_ext[rb])
                            local_p[ra] = rb
                            local_sz[rb] = sa + sb
                    if ok:
                        kept.append(m)
                    else:
                        pruned += 1
                new_allowed.append(kept)
            allowed = new_allowed
            if pruned == 0:
                break

        # Backtrack over any remaining components if needed (for general inputs)
        assert all(len(a) == 1 for a in allowed), "Ambiguous matchings remain"
        assert all(
            len(comp_matchings[cid][allowed[cid][0]]) == 1 for cid in range(len(comps))
        ), "Ambiguous tile assignments remain"

    out_chars = [
        [next(iter(poss[r][c])) if len(poss[r][c]) == 1 else "." for c in range(cols)]
        for r in range(rows)
    ]
    if comps:
        for cid, a in enumerate(allowed):
            sol = comp_matchings[cid][a[0]][0]
            for (r, c), t in sol.items():
                out_chars[r][c] = t

    out_grid = ["".join(row) for row in out_chars]

    # Verify solution validity: matches input, locally consistent, single closed loop
    non_obs = []
    for r in range(rows):
        for c in range(cols):
            if lines[r][c] != ".":
                assert out_grid[r][c] == lines[r][c], f"Mismatch with input at ({r}, {c})"
            if out_grid[r][c] != "#":
                assert out_grid[r][c] in TILES
                non_obs.append((r, c))
                tt = TILES[out_grid[r][c]]
                for dr, dc, md, od in DIRS:
                    nr, nc = r + dr, c + dc
                    if not (0 <= nr < rows and 0 <= nc < cols) or out_grid[nr][nc] == "#":
                        assert tt[md] == 0
                    else:
                        assert TILES[out_grid[nr][nc]][od] == tt[md]

    vis = {non_obs[0]}
    dq = deque([non_obs[0]])
    while dq:
        cr, cc = dq.popleft()
        tt = TILES[out_grid[cr][cc]]
        for dr, dc, md, _ in DIRS:
            if tt[md]:
                nr, nc = cr + dr, cc + dc
                if (nr, nc) not in vis:
                    vis.add((nr, nc))
                    dq.append((nr, nc))
    assert len(vis) == len(non_obs), f"Expected 1 loop, visited {len(vis)} / {len(non_obs)}"

    return out_grid, score_grid(out_grid)


def test_examples() -> None:
    ex1 = [
        "...#..",
        "......",
        "F...F.",
        "L..7..",
        "......",
        "...#..",
    ]
    ex1_p1_expected = [
        "F-7#F7",
        "L.....",
        "F..JF.",
        "L..7..",
        "F.....",
        "L-J#LJ",
    ]
    out1, score1 = solve_part1(ex1)
    assert out1 == ex1_p1_expected, f"ex1 p1 grid mismatch: {out1}"
    assert score1 == 290521, f"ex1 p1 score mismatch: {score1}"

    ex1_p2_expected = [
        "F-7#F7",
        "L7|FJ|",
        "FJLJFJ",
        "L7F7L7",
        "FJ|L7|",
        "L-J#LJ",
    ]
    out1_p2, score1_p2 = solve_part2(ex1)
    assert out1_p2 == ex1_p2_expected, f"ex1 p2 grid mismatch: {out1_p2}"
    assert score1_p2 == 662985, f"ex1 p2 score mismatch: {score1_p2}"

    ex2 = [
        "F-7",
        "|#|",
        "L-J",
    ]
    out2, score2 = solve_part1(ex2)
    assert out2 == ex2
    assert score2 == 50104, f"ex2 score mismatch: {score2}"

    ex3 = [
        "..........",
        ".|.F..|...",
        "..|....-..",
        "...L.F-..J",
        "L...#...-.",
        ".....-...|",
        "..7#L..|..",
        "|.........",
        "..||..-.-.",
        "..........",
    ]
    ex3_p1_expected = [
        "F7F-.....7",
        "|||F..|L..",
        "..||FJL-..",
        "...LJF-..J",
        "L..7#L..-7",
        "F..JF-.F7|",
        "|F7#L..|||",
        "|||F...JLJ",
        "||||..---7",
        "LJLJL----J",
    ]
    out3, score3 = solve_part1(ex3)
    assert out3 == ex3_p1_expected, f"ex3 p1 grid mismatch: {out3}"
    assert score3 == 1853455, f"ex3 p1 score mismatch: {score3}"

    ex3_p2_expected = [
        "F7F-7F7F-7",
        "|||FJ||L7|",
        "||||FJL-J|",
        "|LJLJF---J",
        "L--7#L---7",
        "F--JF-7F7|",
        "|F7#L7||||",
        "|||F7|LJLJ",
        "|||||L---7",
        "LJLJL----J",
    ]
    out3_p2, score3_p2 = solve_part2(ex3)
    assert out3_p2 == ex3_p2_expected, f"ex3 p2 grid mismatch: {out3_p2}"
    assert score3_p2 == 2663193, f"ex3 p2 score mismatch: {score3_p2}"


def main() -> None:
    test_examples()
    input_path = Path("inputs/day09/puzzle_input.txt")
    lines = input_path.read_text().splitlines()
    assert all(len(line) == len(lines[0]) for line in lines)
    _, part1_score = solve_part1(lines)
    _, part2_score = solve_part2(lines)
    print(f"Part 1: {part1_score}")
    print(f"Part 2: {part2_score}")


if __name__ == "__main__":
    main()
