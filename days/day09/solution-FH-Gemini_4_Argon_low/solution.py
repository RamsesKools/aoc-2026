from collections import deque
from pathlib import Path

# Directions: 0=Up, 1=Right, 2=Down, 3=Left
DR = (-1, 0, 1, 0)
DC = (0, 1, 0, -1)
OPP = (2, 3, 0, 1)

SHAPES = {
    '|': (True, False, True, False),
    '-': (False, True, False, True),
    'F': (False, True, True, False),
    '7': (False, False, True, True),
    'L': (True, True, False, False),
    'J': (True, False, False, True),
}

TUPLE_TO_SHAPE = {v: k for k, v in SHAPES.items()}

BASE_TIME = {
    '|': 2,
    '-': 3,
    'F': 5,
    '7': 7,
    'L': 11,
    'J': 13,
}


def deduce_board(lines: list[str]) -> list[list[str]]:
    R = len(lines)
    C = len(lines[0])
    grid = [list(line) for line in lines]

    state = [[[None] * 4 for _ in range(C)] for _ in range(R)]
    q = deque()

    def set_edge(r, c, d, val):
        if 0 <= r < R and 0 <= c < C:
            if state[r][c][d] is None:
                state[r][c][d] = val
                q.append((r, c))
            elif state[r][c][d] != val:
                raise ValueError(f"Contradiction at ({r}, {c}) dir {d}: {state[r][c][d]} vs {val}")

        nr, nc = r + DR[d], c + DC[d]
        od = OPP[d]
        if 0 <= nr < R and 0 <= nc < C:
            if state[nr][nc][od] is None:
                state[nr][nc][od] = val
                q.append((nr, nc))
            elif state[nr][nc][od] != val:
                raise ValueError(f"Contradiction at neighbor ({nr}, {nc}) dir {od}")

    for r in range(R):
        for c in range(C):
            ch = grid[r][c]
            for d in range(4):
                nr, nc = r + DR[d], c + DC[d]
                if not (0 <= nr < R and 0 <= nc < C):
                    set_edge(r, c, d, False)

            if ch == '#':
                for d in range(4):
                    set_edge(r, c, d, False)
            elif ch in SHAPES:
                conn = SHAPES[ch]
                for d in range(4):
                    set_edge(r, c, d, conn[d])
            else:
                q.append((r, c))

    while q:
        r, c = q.popleft()
        if grid[r][c] == '#':
            continue
        st = state[r][c]
        true_cnt = sum(1 for x in st if x is True)
        false_cnt = sum(1 for x in st if x is False)

        if true_cnt > 2 or false_cnt > 2:
            raise ValueError(f"Invalid degree at ({r}, {c}): {st}")

        if true_cnt == 2 and false_cnt < 2:
            for d in range(4):
                if st[d] is None:
                    set_edge(r, c, d, False)
        elif false_cnt == 2 and true_cnt < 2:
            for d in range(4):
                if st[d] is None:
                    set_edge(r, c, d, True)

    result = [row[:] for row in grid]
    for r in range(R):
        for c in range(C):
            if result[r][c] == '.':
                st = tuple(state[r][c])
                if None not in st:
                    result[r][c] = TUPLE_TO_SHAPE[st]
    return result


def deduce_full_loop(lines: list[str]) -> list[list[str]]:
    R = len(lines)
    C = len(lines[0])
    grid = [list(line) for line in lines]
    total_traces = sum(1 for r in range(R) for c in range(C) if grid[r][c] != '#')

    # Represent edges:
    # Horizontal edges: H[r][c] between (r, c) and (r, c+1) for 0 <= r < R, 0 <= c < C-1
    # Vertical edges: V[r][c] between (r, c) and (r+1, c) for 0 <= r < R-1, 0 <= c < C
    # state[r][c][d] for quick lookup
    state = [[[None] * 4 for _ in range(C)] for _ in range(R)]
    # Endpoint tracking for chains of True edges:
    # end[r][c] = (er, ec) of the other end of the path of True edges containing (r, c),
    # and path_len[r][c] = number of True edges in that path (stored at endpoints).
    end = [[(r, c) for c in range(C)] for r in range(R)]
    path_edges = [[0 for _ in range(C)] for _ in range(R)]
    total_true_edges = 0

    q = deque()

    def get_neighbor(r, c, d):
        return r + DR[d], c + DC[d]

    def set_edge(r, c, d, val):
        nonlocal total_true_edges
        nr, nc = r + DR[d], c + DC[d]
        od = OPP[d]

        cur = state[r][c][d]
        if cur is not None:
            if cur != val:
                raise ValueError("Contradiction")
            return

        state[r][c][d] = val
        q.append((r, c))
        if 0 <= nr < R and 0 <= nc < C:
            state[nr][nc][od] = val
            q.append((nr, nc))

        if val is True:
            total_true_edges += 1
            # Connect (r, c) and (nr, nc)
            e1 = end[r][c]
            e2 = end[nr][nc]
            if e1 == (nr, nc):
                # Closing a cycle!
                if total_true_edges != total_traces:
                    raise ValueError("Premature cycle")
            else:
                new_len = path_edges[e1[0]][e1[1]] + path_edges[e2[0]][e2[1]] + 1
                end[e1[0]][e1[1]] = e2
                end[e2[0]][e2[1]] = e1
                path_edges[e1[0]][e1[1]] = new_len
                path_edges[e2[0]][e2[1]] = new_len
                # Check if e1 and e2 are adjacent and have an undecided edge between them
                if new_len < total_traces - 1:
                    er1, ec1 = e1
                    er2, ec2 = e2
                    for dir_check in range(4):
                        if er1 + DR[dir_check] == er2 and ec1 + DC[dir_check] == ec2:
                            if state[er1][ec1][dir_check] is None:
                                set_edge(er1, ec1, dir_check, False)

    def propagate():
        while q:
            r, c = q.popleft()
            if grid[r][c] == '#':
                continue
            st = state[r][c]
            true_cnt = sum(1 for x in st if x is True)
            false_cnt = sum(1 for x in st if x is False)

            if true_cnt > 2 or false_cnt > 2:
                raise ValueError("Invalid degree")

            if true_cnt == 2 and false_cnt < 2:
                for d in range(4):
                    if st[d] is None:
                        set_edge(r, c, d, False)
            elif false_cnt == 2 and true_cnt < 2:
                for d in range(4):
                    if st[d] is None:
                        set_edge(r, c, d, True)

            # Also check if any undecided edge from (r, c) would form a premature cycle
            st = state[r][c]
            true_cnt = sum(1 for x in st if x is True)
            if true_cnt == 1 and total_true_edges < total_traces - 1:
                other_end = end[r][c]
                for d in range(4):
                    if st[d] is None:
                        nr, nc = r + DR[d], c + DC[d]
                        if (nr, nc) == other_end:
                            set_edge(r, c, d, False)

    # Initialize
    for r in range(R):
        for c in range(C):
            ch = grid[r][c]
            for d in range(4):
                nr, nc = r + DR[d], c + DC[d]
                if not (0 <= nr < R and 0 <= nc < C):
                    set_edge(r, c, d, False)
            if ch == '#':
                for d in range(4):
                    set_edge(r, c, d, False)
            elif ch in SHAPES:
                conn = SHAPES[ch]
                for d in range(4):
                    set_edge(r, c, d, conn[d])
            else:
                q.append((r, c))

    propagate()

    # Check if any undecided cells remain; if so, use backtracking with state copy
    def solve_bt(st_cur, end_cur, pe_cur, tot_true):
        nonlocal state, end, path_edges, total_true_edges, q
        # Find an undecided cell with fewest possibilities (preferring one with 1 True or 1 False)
        best = None
        for r in range(R):
            for c in range(C):
                if grid[r][c] != '#':
                    for d in range(4):
                        if st_cur[r][c][d] is None:
                            # Count knowns at (r,c)
                            k = sum(1 for x in st_cur[r][c] if x is not None)
                            if best is None or k > best[0]:
                                best = (k, r, c, d)
                                if k == 2:
                                    break
                    if best and best[0] == 2:
                        break
            if best and best[0] == 2:
                break

        if best is None:
            return st_cur if tot_true == total_traces else None

        _, r, c, d = best
        for val in (True, False):
            state = [[row[:] for row in mat] for mat in st_cur]
            end = [row[:] for row in end_cur]
            path_edges = [row[:] for row in pe_cur]
            total_true_edges = tot_true
            q = deque()
            try:
                set_edge(r, c, d, val)
                propagate()
                res = solve_bt(state, end, path_edges, total_true_edges)
                if res is not None:
                    return res
            except ValueError:
                pass
        return None

    undecided = sum(1 for r in range(R) for c in range(C) if grid[r][c] != '#' and None in state[r][c])
    if undecided > 0:
        print(f"After initial single-loop propagation, {undecided} cells still undecided. Running backtracking...")
        final_state = solve_bt(state, end, path_edges, total_true_edges)
        assert final_state is not None, "No solution found!"
        state = final_state

    result = [row[:] for row in grid]
    for r in range(R):
        for c in range(C):
            if result[r][c] != '#':
                st = tuple(state[r][c])
                result[r][c] = TUPLE_TO_SHAPE[st]
    return result


def score_board(board: list[list[str]]) -> int:
    total = 0
    for r, row in enumerate(board):
        for c, ch in enumerate(row):
            if ch in BASE_TIME:
                pos_factor = 1 + r + 1000 * c
                total += BASE_TIME[ch] * pos_factor
    return total


def solve_part1(text: str) -> int:
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    board = deduce_board(lines)
    return score_board(board)


def solve_part2(text: str) -> int:
    lines = [line.strip() for line in text.strip().splitlines() if line.strip()]
    board = deduce_full_loop(lines)
    return score_board(board)


def test_examples():
    ex1 = """
...#..
......
F...F.
L..7..
......
...#..
"""
    assert solve_part1(ex1) == 290521
    assert solve_part2(ex1) == 662985

    ex2 = """
F-7
|#|
L-J
"""
    assert solve_part1(ex2) == 50104

    ex3 = """
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
"""
    assert solve_part1(ex3) == 1853455
    assert solve_part2(ex3) == 2663193
    print("All Part 1 and Part 2 examples passed!")


if __name__ == "__main__":
    test_examples()
    input_path = Path("inputs/day09/puzzle_input.txt")
    if input_path.exists():
        text = input_path.read_text()
        ans1 = solve_part1(text)
        print(f"Part 1: {ans1}")
        ans2 = solve_part2(text)
        print(f"Part 2: {ans2}")
