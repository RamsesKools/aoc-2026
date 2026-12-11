from collections import deque
from pathlib import Path
import sys


SHAPES = {
    "|": 0b0101,  # up, down
    "-": 0b1010,  # right, left
    "F": 0b0110,  # right, down
    "7": 0b1100,  # down, left
    "L": 0b0011,  # up, right
    "J": 0b1001,  # up, left
    "#": 0,
}
TIMES = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
NAMES = {mask: name for name, mask in SHAPES.items()}
DIRECTIONS = ((-1, 0, 1, 4), (0, 1, 2, 8), (1, 0, 4, 1), (0, -1, 8, 2))


def repair(text: str) -> list[str]:
    rows = text.strip().splitlines()
    if not rows or not rows[0] or any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("Board must be a nonempty rectangle")
    height, width = len(rows), len(rows[0])
    domains = []
    for y, row in enumerate(rows):
        for x, tile in enumerate(row):
            candidates = {SHAPES[name] for name in TIMES} if tile == "." else {SHAPES[tile]}
            for dy, dx, bit, _ in DIRECTIONS:
                if not (0 <= y + dy < height and 0 <= x + dx < width):
                    candidates = {mask for mask in candidates if not mask & bit}
            if not candidates:
                raise ValueError(f"No valid shape at ({x}, {y})")
            domains.append(candidates)

    queue = deque(range(width * height))
    queued = set(queue)
    while queue:
        index = queue.popleft()
        queued.remove(index)
        y, x = divmod(index, width)
        for dy, dx, bit, opposite in DIRECTIONS:
            ny, nx = y + dy, x + dx
            if not (0 <= ny < height and 0 <= nx < width):
                continue
            neighbor = ny * width + nx
            allowed = {bool(mask & bit) for mask in domains[index]}
            revised = {mask for mask in domains[neighbor] if bool(mask & opposite) in allowed}
            if not revised:
                raise ValueError(f"Incompatible traces at ({x}, {y}) and ({nx}, {ny})")
            if revised != domains[neighbor]:
                domains[neighbor] = revised
                if neighbor not in queued:
                    queue.append(neighbor)
                    queued.add(neighbor)

    return [
        "".join(
            NAMES[next(iter(domain))] if len(domain) == 1 else "."
            for domain in domains[y * width : (y + 1) * width]
        )
        for y in range(height)
    ]


def print_time(rows: list[str]) -> int:
    return sum(
        TIMES.get(tile, 0) * (1 + y + 1000 * x)
        for y, row in enumerate(rows)
        for x, tile in enumerate(row)
    )


class Circuit:
    """Search for a degree-two spanning circuit, rejecting premature loops."""

    def __init__(self, rows: list[str]):
        self.rows = rows
        positions = [
            (y, x)
            for y, row in enumerate(rows)
            for x, tile in enumerate(row)
            if tile != "#"
        ]
        self.positions = positions
        indices = {position: index for index, position in enumerate(positions)}
        self.edges = []
        self.adjacent = [[] for _ in positions]
        for index, (y, x) in enumerate(positions):
            for dy, dx, bit, opposite in DIRECTIONS:
                other = indices.get((y + dy, x + dx))
                if other is not None and index < other:
                    edge = len(self.edges)
                    self.edges.append((index, other, bit, opposite))
                    self.adjacent[index].append((edge, bit))
                    self.adjacent[other].append((edge, opposite))

        self.state = [0] * len(self.edges)  # 0 unknown, 1 present, -1 absent
        self.unknown = set(range(len(self.edges)))
        self.degree = [0] * len(positions)
        self.remaining = [len(adjacent) for adjacent in self.adjacent]
        self.parent = list(range(len(positions)))
        self.size = [1] * len(positions)
        self.trail = []
        self.queue = deque(range(len(positions)))

        for index, (y, x) in enumerate(positions):
            tile = rows[y][x]
            if tile != ".":
                mask = SHAPES[tile]
                for edge, bit in self.adjacent[index]:
                    if not self.assign(edge, 1 if mask & bit else -1):
                        raise ValueError("Incompatible fixed traces")

    def root(self, node: int) -> int:
        while self.parent[node] != node:
            node = self.parent[node]
        return node

    def assign(self, edge: int, value: int) -> bool:
        old = self.state[edge]
        if old:
            return old == value
        a, b, _, _ = self.edges[edge]
        merged = None
        if value == 1:
            root_a, root_b = self.root(a), self.root(b)
            if root_a == root_b:
                if self.size[root_a] != len(self.positions):
                    return False
            else:
                if self.size[root_a] < self.size[root_b]:
                    root_a, root_b = root_b, root_a
                self.parent[root_b] = root_a
                self.size[root_a] += self.size[root_b]
                merged = (root_a, root_b)
        self.trail.append((edge, merged))
        self.state[edge] = value
        self.unknown.remove(edge)
        for node in (a, b):
            self.remaining[node] -= 1
            if value == 1:
                self.degree[node] += 1
            self.queue.append(node)
        return True

    def undo(self, checkpoint: int) -> None:
        while len(self.trail) > checkpoint:
            edge, merged = self.trail.pop()
            a, b, _, _ = self.edges[edge]
            for node in (a, b):
                self.remaining[node] += 1
                if self.state[edge] == 1:
                    self.degree[node] -= 1
            self.state[edge] = 0
            self.unknown.add(edge)
            if merged is not None:
                root_a, root_b = merged
                self.size[root_a] -= self.size[root_b]
                self.parent[root_b] = root_b
        self.queue.clear()

    def propagate(self) -> bool:
        while True:
            while self.queue:
                node = self.queue.popleft()
                degree = self.degree[node]
                remaining = self.remaining[node]
                if degree > 2 or degree + remaining < 2:
                    return False
                if remaining and (degree == 2 or degree + remaining == 2):
                    value = -1 if degree == 2 else 1
                    for edge, _ in self.adjacent[node]:
                        if self.state[edge] == 0 and not self.assign(edge, value):
                            return False
            # An edge inside an existing path would close it. It is only
            # permitted after the path has reached every non-obstruction tile.
            forbidden = [
                edge
                for edge in self.unknown
                if self.root(self.edges[edge][0]) == self.root(self.edges[edge][1])
                and self.size[self.root(self.edges[edge][0])] < len(self.positions)
            ]
            if not forbidden:
                return True
            for edge in forbidden:
                if not self.assign(edge, -1):
                    return False

    def search(self) -> bool:
        if not self.propagate():
            return False
        if not self.unknown:
            return True
        # Prefer endpoints of established paths; these usually have two
        # possible continuations, so a choice quickly triggers deductions.
        edge = min(
            self.unknown,
            key=lambda e: sum(self.remaining[node] for node in self.edges[e][:2]),
        )
        checkpoint = len(self.trail)
        for value in (1, -1):
            if self.assign(edge, value) and self.search():
                return True
            self.undo(checkpoint)
        return False

    def solved_rows(self) -> list[str]:
        if not self.search():
            raise ValueError("No single circuit satisfies the board")
        result = [list(row) for row in self.rows]
        for node, (y, x) in enumerate(self.positions):
            mask = sum(bit for edge, bit in self.adjacent[node] if self.state[edge] == 1)
            result[y][x] = NAMES[mask]
        return ["".join(row) for row in result]


def complete_circuit(rows: list[str]) -> list[str]:
    # Search depth can exceed Python's default on larger boards.
    sys.setrecursionlimit(max(sys.getrecursionlimit(), len(rows) * len(rows[0]) + 100))
    return Circuit(rows).solved_rows()


def main() -> None:
    input_path = Path("inputs/day09/puzzle_input.txt")
    repaired = repair(input_path.read_text())
    print(f"Part 1: {print_time(repaired)}")
    print(f"Part 2: {print_time(complete_circuit(repaired))}")


if __name__ == "__main__":
    main()
