"""Day 10 Part Two: one instruction sequence moves every robot at once.

Every robot lives in its own sealed-off maze with one shelter, so we need the
shortest word that takes all of them to their shelters at the same time. That is
a shortest path through the product of the mazes, which can be huge (17^12 for
twelve robots), so we use A*: robots are split into blocks small enough to solve
exactly (backwards BFS from the goal), and the hardest block's distance is a
lower bound for the whole group. The bound is consistent, so A* is optimal.
"""

from math import prod

from solution import Pos, distances, find

# (name, row step, column step)
DIRECTIONS = (("U", -1, 0), ("D", 1, 0), ("L", 0, -1), ("R", 0, 1))
MAX_BLOCK_STATES = 2_500_000


class Machine:
    """Positions of one or more robots as a single number, with move tables."""

    def __init__(self, size: int, start: int, goal: int, moves: list[list[int]]):
        self.size, self.start, self.goal, self.moves = size, start, goal, moves

    def __mul__(self, other: "Machine") -> "Machine":
        n = other.size
        return Machine(
            self.size * n,
            self.start * n + other.start,
            self.goal * n + other.goal,
            [
                [a * n + b for a in mine for b in theirs]
                for mine, theirs in zip(self.moves, other.moves)
            ],
        )

    def distances_to_goal(self) -> list[int]:
        """Instructions needed from each state (-1 if the goal is unreachable)."""
        # Reverse edges as linked lists, to keep memory flat.
        head = [-1] * self.size
        links: list[int] = []
        sources: list[int] = []
        for table in self.moves:
            for source, target in enumerate(table):
                if source != target:
                    links.append(head[target])
                    head[target] = len(sources)
                    sources.append(source)
        dist = [-1] * self.size
        dist[self.goal] = 0
        frontier = [self.goal]
        steps = 0
        while frontier:
            steps += 1
            reached = []
            for state in frontier:
                edge = head[state]
                while edge >= 0:
                    source = sources[edge]
                    if dist[source] < 0:
                        dist[source] = steps
                        reached.append(source)
                    edge = links[edge]
            frontier = reached
        return dist


def robot_machine(grid: list[str], robot: Pos) -> Machine:
    area = distances(grid, robot)
    cells = sorted(area)
    index = {cell: i for i, cell in enumerate(cells)}
    shelters = [s for s in find(grid, "S") if s in area]
    assert len(shelters) == 1, "expected one shelter per maze"
    assert sum(r in area for r in find(grid, "@")) == 1, "expected one robot per maze"
    moves = [
        [index.get((r + dr, c + dc), index[r, c]) for r, c in cells]
        for _, dr, dc in DIRECTIONS
    ]
    return Machine(len(cells), index[robot], index[shelters[0]], moves)


def make_blocks(grid: list[str]) -> list[Machine]:
    robots = find(grid, "@")
    shelters = find(grid, "S")

    def solo_distance(robot: Pos) -> int:
        area = distances(grid, robot)
        return next(area[s] for s in shelters if s in area)

    # Putting the robots with the longest walks together gives a tighter bound.
    blocks: list[Machine] = []
    for robot in sorted(robots, key=solo_distance, reverse=True):
        machine = robot_machine(grid, robot)
        if blocks and blocks[-1].size * machine.size <= MAX_BLOCK_STATES:
            blocks[-1] = blocks[-1] * machine
        else:
            blocks.append(machine)
    return blocks


def shortest_broadcast(grid: list[str]) -> str:
    """A shortest instruction sequence that shelters every robot."""
    blocks = make_blocks(grid)
    bounds = [block.distances_to_goal() for block in blocks]
    sizes = [block.size for block in blocks]
    assert all(bound[b.start] >= 0 for b, bound in zip(blocks, bounds))

    def encode(parts) -> int:
        key = 0
        for part, size in zip(parts, sizes):
            key = key * size + part
        return key

    start = tuple(b.start for b in blocks)
    goal = encode(b.goal for b in blocks)
    start_key = encode(start)
    estimate = max(bound[s] for bound, s in zip(bounds, start))
    # parent[key] = (previous key, direction) along the best path found so far
    parent: dict[int, tuple[int, int] | None] = {start_key: None}
    cost = {start_key: 0}
    queue: dict[int, list[tuple[int, tuple[int, ...]]]] = {estimate: [(0, start)]}

    while queue:
        total = min(queue)
        bucket = queue[total]
        while bucket:
            steps, parts = bucket.pop()
            key = encode(parts)
            if steps > cost[key]:
                continue
            if key == goal:
                word = []
                while (link := parent[key]) is not None:
                    key, d = link
                    word.append(DIRECTIONS[d][0])
                return "".join(reversed(word))
            for d in range(4):
                moved = tuple(b.moves[d][p] for b, p in zip(blocks, parts))
                moved_key = encode(moved)
                if moved_key in cost and cost[moved_key] <= steps + 1:
                    continue
                worst = 0
                for bound, p in zip(bounds, moved):
                    h = bound[p]
                    if h < 0:
                        break
                    if h > worst:
                        worst = h
                else:
                    cost[moved_key] = steps + 1
                    parent[moved_key] = (key, d)
                    queue.setdefault(steps + 1 + worst, []).append((steps + 1, moved))
        del queue[total]
    raise ValueError("the robots can never all be sheltered")


def replay(grid: list[str], word: str) -> bool:
    """Run the instructions directly on the map: do all robots end in shelters?"""
    robots = find(grid, "@")
    steps = {name: (dr, dc) for name, dr, dc in DIRECTIONS}
    for instruction in word:
        dr, dc = steps[instruction]
        robots = [
            (r + dr, c + dc) if grid[r + dr][c + dc] != "#" else (r, c)
            for r, c in robots
        ]
        assert len(set(robots)) == len(robots)
    return all(grid[r][c] == "S" for r, c in robots)


def solve(regions: list[list[str]]) -> int:
    lengths = []
    for number, grid in enumerate(regions, 1):
        word = shortest_broadcast(grid)
        assert replay(grid, word)
        print(f"  region {number}: {len(word)}", flush=True)
        lengths.append(len(word))
    print("  lengths:", lengths)
    return prod(lengths)


if __name__ == "__main__":
    from solution import EXAMPLE, INPUT, parse

    examples = parse(EXAMPLE)
    assert replay(examples[0], "RRRRDLLLLDDDDRRUURRDD")
    assert replay(examples[1], "DDRRRRDDLLDRDRRR")
    assert replay(examples[2], "RRRLDLLDDDDRRDDRRRRUULLLUURRRRDDDD")
    assert [len(shortest_broadcast(g)) for g in examples] == [21, 16, 34]
    print("Examples OK")

    print("Part 2:", solve(parse(INPUT.read_text())))
