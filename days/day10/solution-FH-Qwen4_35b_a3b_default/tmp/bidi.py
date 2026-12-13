from collections import deque

DIRS = {'U': (0, -1), 'D': (0, 1), 'L': (-1, 0), 'R': (1, 0)}
OPPOSITE = {'U': 'D', 'D': 'U', 'L': 'R', 'R': 'L'}


def forward_step(state, d, walk):
    dx, dy = DIRS[d]
    return tuple(sorted((x + dx, y + dy) if (x + dx, y + dy) in walk else (x, y)
                        for x, y in state))


def backward_step(state, d, walk):
    """Undo one instruction: move every robot by -d if the resulting tile is
    walkable; any robot that cannot move backwards makes the instruction
    invalid (we skip those)."""
    dx, dy = DIRS[d]
    new = []
    for (x, y) in state:
        nx, ny = x - dx, y - dy
        if (nx, ny) in walk:
            new.append((nx, ny))
        else:
            return None
    t = tuple(sorted(new))
    return t


def bidirectional(walk, robots, shelters, cap=8_000_000):
    start = tuple(sorted(robots))
    goals = [tuple(sorted(shelters))]  # any permutation counts as a goal
    # Forward BFS
    fwd = {start: 0}
    fq = deque([start])
    # Backward BFS from any goal state
    bwd = {}
    bq = deque()
    for g in goals:
        bwd[g] = 0
        bq.append(g)
    while fq or bq:
        # meet?
        for state, d in fwd.items():
            if state in bwd:
                return d + bwd[state]
        if len(fwd) + len(bwd) > cap:
            return 'cap'
        # expand the smaller frontier
        if len(fq) <= len(bq):
            state = fq.popleft()
            d = fwd[state]
            for name in DIRS:
                ns = forward_step(state, name, walk)
                if ns not in fwd:
                    fwd[ns] = d + 1
                    fq.append(ns)
                    if ns in bwd:
                        return d + 1 + bwd[ns]
        else:
            state = bq.popleft()
            d = bwd[state]
            for name in DIRS:
                ns = backward_step(state, name, walk)
                if ns is None or ns in bwd:
                    continue
                bwd[ns] = d + 1
                bq.append(ns)
                if ns in fwd:
                    return d + 1 + fwd[ns]
    return None
