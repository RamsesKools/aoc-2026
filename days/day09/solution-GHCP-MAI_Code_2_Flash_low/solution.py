from pathlib import Path

SHAPES = {
    "|": frozenset(((-1, 0), (1, 0))),
    "-": frozenset(((0, -1), (0, 1))),
    "F": frozenset(((1, 0), (0, 1))),
    "7": frozenset(((1, 0), (0, -1))),
    "L": frozenset(((-1, 0), (0, 1))),
    "J": frozenset(((-1, 0), (0, -1))),
}
BASE = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
DIRECTION_NAMES = {(-1, 0): "U", (1, 0): "D", (0, -1): "L", (0, 1): "R"}


def solve(lines):
    board = [list(line) for line in lines]
    h, w = len(board), len(board[0])

    def in_bounds(r, c):
        return 0 <= r < h and 0 <= c < w

    for r in range(h):
        if len(board[r]) != w:
            raise ValueError("board rows have different widths")

    deduced = {}
    domains = {}
    for r, row in enumerate(board):
        for c, tile in enumerate(row):
            if tile == ".":
                possible = set(SHAPES)
                domains[(r, c)] = possible
            elif tile in SHAPES:
                deduced[(r, c)] = tile

    changed = True
    while changed:
        changed = False
        for pos in list(domains):
            r, c = pos
            possible = domains[pos]
            filtered = set()
            for shape in possible:
                ports = SHAPES[shape]
                valid = True
                for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nr, nc = r + dr, c + dc
                    neighbor_pos = (nr, nc)
                    connected = (dr, dc) in ports
                    if not in_bounds(nr, nc) or not (0 <= nr < h and 0 <= nc < w):
                        if connected:
                            valid = False
                        continue
                    neighbor = board[nr][nc]
                    if neighbor == "#":
                        if connected:
                            valid = False
                    elif neighbor in SHAPES:
                        known_ports = SHAPES[neighbor]
                        if connected != ((-dr, -dc) in known_ports):
                            valid = False
                    elif neighbor == "." and neighbor_pos in deduced:
                        known_ports = SHAPES[deduced[neighbor_pos]]
                        if connected != ((-dr, -dc) in known_ports):
                            valid = False
                if valid:
                    filtered.add(shape)
            if len(filtered) == 1 and possible != filtered:
                shape = next(iter(filtered))
                deduced[pos] = shape
                board[r][c] = shape
                domains.pop(pos)
                changed = True
            elif filtered:
                domains[pos] = filtered
            else:
                domains[pos] = set()

    total = 0
    for (r, c), shape in deduced.items():
        factor = 1 + r + 1000 * c
        total += BASE[shape] * factor
    return total



def solve_full(lines):
    board = [list(line) for line in lines]
    h, w = len(board), len(board[0])
    dirs = ((-1, 0), (1, 0), (0, -1), (0, 1))

    def in_bounds(r, c):
        return 0 <= r < h and 0 <= c < w

    domains = {}
    for r in range(h):
        for c in range(w):
            tile = board[r][c]
            if tile == "#":
                continue
            if tile in SHAPES:
                domains[(r, c)] = {tile}
            elif tile == ".":
                domains[(r, c)] = set(SHAPES)

    def port_possible(pos, dr, dc):
        r, c = pos
        nr, nc = r + dr, c + dc
        if not in_bounds(nr, nc):
            return set()
        if (nr, nc) not in domains:
            return set()
        return {shape for shape in domains[(nr, nc)]
                if (-dr, -dc) in SHAPES[shape]}

    def propagate():
        queue = list(domains)
        in_queue = set(queue)
        while queue:
            pos = queue.pop()
            in_queue.discard(pos)
            r, c = pos
            possible = domains[pos]
            filtered = set()
            for shape in possible:
                ports = SHAPES[shape]
                valid = True
                for dr, dc in dirs:
                    nr, nc = r + dr, c + dc
                    neighbor_pos = (nr, nc)
                    connected = (dr, dc) in ports
                    if not in_bounds(nr, nc) or neighbor_pos not in domains:
                        if connected:
                            valid = False
                            break
                    else:
                        neighbor_possible = domains[neighbor_pos]
                        reciprocal = [(-dr, -dc) in SHAPES[n]
                                      for n in neighbor_possible]
                        if connected:
                            if not any(reciprocal):
                                valid = False
                                break
                        elif all(reciprocal):
                            valid = False
                            break
                if valid:
                    filtered.add(shape)
            if filtered != possible:
                if not filtered:
                    return False
                domains[pos] = filtered
                r, c = pos
                for dr, dc in dirs:
                    neighbor = (r + dr, c + dc)
                    if neighbor in domains and neighbor not in in_queue:
                        queue.append(neighbor)
                        in_queue.add(neighbor)
        return True

    if not propagate():
        raise RuntimeError("no repair")
    print("propagated unresolved", sum(len(v) > 1 for v in domains.values()), "of", len(domains))

    nodes = [pos for pos in domains]
    if all(len(domains[pos]) == 1 for pos in nodes):
        solution = True
    else:
        solution = False

    def single_component():
        start = next(iter(domains))
        seen = {start}
        stack = [start]
        while stack:
            r, c = stack.pop()
            shape = next(iter(domains[(r, c)]))
            for dr, dc in SHAPES[shape]:
                neighbor = (r + dr, c + dc)
                if neighbor in domains and neighbor not in seen:
                    seen.add(neighbor)
                    stack.append(neighbor)
        return len(seen) == len(domains)

    if solution and single_component():
        pass
    else:
        solution = False
        def search(depth=0):
            if not domains:
                return False
            unresolved = [pos for pos, possible in domains.items() if len(possible) > 1]
            if not unresolved:
                return single_component()
            pos = min(unresolved,
                       key=lambda p: (len(domains[p]),
                                      -sum(len(domains[n]) for n in ((p[0]-1,p[1]),(p[0]+1,p[1]),(p[0],p[1]-1),(p[0],p[1]+1)) if n in domains)))
            possible = sorted(domains[pos])
            original = {p: set(v) for p, v in domains.items()}
            for shape in possible:
                domains[pos] = {shape}
                if propagate():
                    unresolved_now = [p for p, v in domains.items() if len(v) > 1]
                    if not unresolved_now:
                        if single_component():
                            return True
                    elif search(depth + 1):
                        return True
                domains.clear()
                domains.update({p: set(v) for p, v in original.items()})
            return False
        if not search():
            raise RuntimeError("no repair")

    total = 0
    for (r, c), possible in domains.items():
        shape = next(iter(possible))
        factor = 1 + r + 1000 * c
        total += BASE[shape] * factor
    return total

if __name__ == "__main__":
    example1 = """...#..
......
F...F.
L..7..
......
...#..""".splitlines()
    example2 = """F-7
|#|
L-J""".splitlines()
    example3 = """..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........""".splitlines()

    print("example1", solve(example1), "expected 290521")
    print("example2", solve(example2), "expected 50104")
    print("example3", solve(example3), "expected 1853455")

    input_path = Path("inputs/day09/puzzle_input.txt")
    answer = solve(input_path.read_text().strip().splitlines())
    print("answer", answer)
    print("answer full", solve_full(input_path.read_text().strip().splitlines()), flush=True)
    print("example1 full", solve_full(example1), "expected 662985")
    print("example2 full", solve_full(example2), "expected 50104")
    print("example3 full", solve_full(example3), "expected 2663193")
