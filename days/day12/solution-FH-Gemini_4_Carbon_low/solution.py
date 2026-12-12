from __future__ import annotations

import heapq
from collections import deque
from pathlib import Path


def parse_schematic(text: str) -> dict[str, tuple[list[str], list[str]]]:
    lines = [line.rstrip() for line in text.strip().splitlines()]
    rooms: dict[str, tuple[list[str], list[str]]] = {}
    i = 0
    while i < len(lines):
        if not lines[i]:
            i += 1
            continue
        assert lines[i].startswith('Room "')
        name = lines[i].split('"')[1]
        i += 1
        while i < len(lines) and not lines[i]:
            i += 1
        rec: list[str] = []
        while i < len(lines) and lines[i]:
            rec.append(lines[i])
            i += 1
        while i < len(lines) and not lines[i]:
            i += 1
        mun: list[str] = []
        while i < len(lines) and lines[i]:
            mun.append(lines[i])
            i += 1
        rooms[name] = (rec, mun)
    return rooms


def solve_part1(rooms: dict[str, tuple[list[str], list[str]]], expansions: int = 8) -> int:
    # General DP over active boundary doorways of each room block at each level.
    # For level 0 (mundane rooms), find all empty cells along the 4 outer walls:
    # side 0=Up (row 0), 1=Down (row M-1), 2=Left (col 0), 3=Right (col M-1).
    sample_rec, sample_mun = next(iter(rooms.values()))
    k = len(sample_rec)
    m = len(sample_mun)

    # Active doors per room at current level:
    # cur_doors[name] = list of (side, offset_tuple)
    # cur_dists[name] = dict[(idx1, idx2) -> min_steps] for idx1 != idx2
    cur_doors: dict[str, list[tuple[int, tuple[int, ...]]]] = {}
    cur_dists: dict[str, dict[tuple[int, int], int]] = {}

    for name, (_, mun) in rooms.items():
        bcells: list[tuple[int, int, int]] = []  # (side, pos, (r,c) encoded)
        coords: list[tuple[int, int]] = []
        for c in range(m):
            if mun[0][c] == ".":
                bcells.append((0, c, len(coords)))
                coords.append((0, c))
            if mun[m - 1][c] == ".":
                bcells.append((1, c, len(coords)))
                coords.append((m - 1, c))
        for r in range(m):
            if mun[r][0] == ".":
                bcells.append((2, r, len(coords)))
                coords.append((r, 0))
            if mun[r][m - 1] == ".":
                bcells.append((3, r, len(coords)))
                coords.append((r, m - 1))

        raw_dists: dict[tuple[int, int], int] = {}
        coord_to_indices: dict[tuple[int, int], list[int]] = {}
        for side, pos, idx in bcells:
            coord_to_indices.setdefault(coords[idx], []).append(idx)

        for idx1, start in enumerate(coords):
            q = deque([(start[0], start[1], 0)])
            seen = {start}
            while q:
                r, c, d = q.popleft()
                if (r, c) in coord_to_indices:
                    for idx2 in coord_to_indices[(r, c)]:
                        if idx1 != idx2:
                            raw_dists[(idx1, idx2)] = d
                for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < m and 0 <= nc < m and mun[nr][nc] == "." and (nr, nc) not in seen:
                        seen.add((nr, nc))
                        q.append((nr, nc, d + 1))

        # Keep only boundary doors that can reach at least one other boundary door
        # (unless we are at the final top-level grid of size 1, which is not the case).
        active_old_indices = [
            idx for idx in range(len(bcells))
            if any((idx, j) in raw_dists for j in range(len(bcells)) if j != idx)
        ]
        remap = {old: new for new, old in enumerate(active_old_indices)}
        cur_doors[name] = [(bcells[old][0], (bcells[old][1],)) for old in active_old_indices]
        cur_dists[name] = {
            (remap[i], remap[j]): d
            for (i, j), d in raw_dists.items()
            if i in remap and j in remap and remap[i] != remap[j]
        }

    opp_side = {0: 1, 1: 0, 2: 3, 3: 2}

    for step in range(expansions + 1):
        is_last = step == expansions
        targets = ["T"] if is_last else list(rooms.keys())
        next_doors: dict[str, list[tuple[int, tuple[int, ...]]]] = {}
        next_dists: dict[str, dict[tuple[int, int], int]] = {}

        for name in targets:
            rec, _ = rooms[name]
            # Build graph over (r, c, door_idx)
            adj: dict[tuple[int, int, int], list[tuple[tuple[int, int, int], int]]] = {}
            side_lookup: dict[tuple[int, int, int, tuple[int, ...]], int] = {}

            for r in range(k):
                for c in range(k):
                    sub = rec[r][c]
                    for idx, (side, offset) in enumerate(cur_doors[sub]):
                        side_lookup[(r, c, side, offset)] = idx
                    for (i1, i2), w in cur_dists[sub].items():
                        adj.setdefault((r, c, i1), []).append(((r, c, i2), w))

            # Connect adjacent subrooms where boundary door offsets match
            for r in range(k):
                for c in range(k):
                    sub = rec[r][c]
                    for idx, (side, offset) in enumerate(cur_doors[sub]):
                        nr, nc = r, c
                        if side == 0:
                            nr -= 1
                        elif side == 1:
                            nr += 1
                        elif side == 2:
                            nc -= 1
                        elif side == 3:
                            nc += 1
                        if 0 <= nr < k and 0 <= nc < k:
                            jdx = side_lookup.get((nr, nc, opp_side[side], offset))
                            if jdx is not None:
                                adj.setdefault((r, c, idx), []).append(((nr, nc, jdx), 1))

            # Collect outer boundary doors of this k x k block
            outer_nodes: list[tuple[int, tuple[int, ...], tuple[int, int, int]]] = []
            for c in range(k):
                for idx, (side, offset) in enumerate(cur_doors[rec[0][c]]):
                    if side == 0:
                        outer_nodes.append((0, (c,) + offset, (0, c, idx)))
                for idx, (side, offset) in enumerate(cur_doors[rec[k - 1][c]]):
                    if side == 1:
                        outer_nodes.append((1, (c,) + offset, (k - 1, c, idx)))
            for r in range(k):
                for idx, (side, offset) in enumerate(cur_doors[rec[r][0]]):
                    if side == 2:
                        outer_nodes.append((2, (r,) + offset, (r, 0, idx)))
                for idx, (side, offset) in enumerate(cur_doors[rec[r][k - 1]]):
                    if side == 3:
                        outer_nodes.append((3, (r,) + offset, (r, k - 1, idx)))

            if is_last:
                # Multi-source Dijkstra from all Left outer doors (side == 2) to all Right outer doors (side == 3)
                dist: dict[tuple[int, int, int], int] = {}
                pq: list[tuple[int, tuple[int, int, int]]] = []
                right_targets = {node for side, _, node in outer_nodes if side == 3}
                for side, _, node in outer_nodes:
                    if side == 2:
                        dist[node] = 0
                        heapq.heappush(pq, (0, node))
                while pq:
                    d, u = heapq.heappop(pq)
                    if u in right_targets:
                        return d
                    if d > dist[u]:
                        continue
                    for v, w in adj.get(u, ()):
                        nd = d + w
                        if nd < dist.get(v, 10**30):
                            dist[v] = nd
                            heapq.heappush(pq, (nd, v))
                raise ValueError("No path from leftmost column to rightmost column")

            node_to_outer: dict[tuple[int, int, int], list[int]] = {}
            for o_idx, (_, _, node) in enumerate(outer_nodes):
                node_to_outer.setdefault(node, []).append(o_idx)

            raw_block_dists: dict[tuple[int, int], int] = {}
            for o_idx1, (_, _, start_node) in enumerate(outer_nodes):
                dist = {start_node: 0}
                pq = [(0, start_node)]
                while pq:
                    d, u = heapq.heappop(pq)
                    if d > dist[u]:
                        continue
                    if u in node_to_outer:
                        for o_idx2 in node_to_outer[u]:
                            if o_idx1 != o_idx2:
                                raw_block_dists[(o_idx1, o_idx2)] = d
                    for v, w in adj.get(u, ()):
                        nd = d + w
                        if nd < dist.get(v, 10**30):
                            dist[v] = nd
                            heapq.heappush(pq, (nd, v))

            active_outer = [
                idx for idx in range(len(outer_nodes))
                if any((idx, j) in raw_block_dists for j in range(len(outer_nodes)) if j != idx)
            ]
            remap = {old: new for new, old in enumerate(active_outer)}
            next_doors[name] = [(outer_nodes[old][0], outer_nodes[old][1]) for old in active_outer]
            next_dists[name] = {
                (remap[i], remap[j]): d
                for (i, j), d in raw_block_dists.items()
                if i in remap and j in remap and remap[i] != remap[j]
            }

        cur_doors = next_doors
        cur_dists = next_dists

    raise AssertionError("Unreachable")


def main() -> None:
    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day12" / "puzzle_input.txt"
    rooms = parse_schematic(input_path.read_text())
    print(f"Part 1: {solve_part1(rooms, 8)}")


if __name__ == "__main__":
    main()
