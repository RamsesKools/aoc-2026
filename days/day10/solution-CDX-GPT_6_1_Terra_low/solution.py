from collections import deque
from array import array
from heapq import heappop, heappush
from itertools import combinations, count
from math import inf, prod
from pathlib import Path
import sys


def minimum_instructions(region: str) -> int:
    lines = region.splitlines()
    walkable = {
        (r, c)
        for r, line in enumerate(lines)
        for c, char in enumerate(line)
        if char != "#"
    }
    robots = [(r, c) for r, line in enumerate(lines) for c, ch in enumerate(line) if ch == "@"]
    shelters = [(r, c) for r, line in enumerate(lines) for c, ch in enumerate(line) if ch == "S"]
    if len(robots) != len(shelters):
        raise ValueError("Expected one shelter per robot")

    distances = []
    for start in robots:
        dist = {start: 0}
        queue = deque([start])
        while queue:
            r, c = queue.popleft()
            for neighbor in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                if neighbor in walkable and neighbor not in dist:
                    dist[neighbor] = dist[r, c] + 1
                    queue.append(neighbor)
        distances.append([dist.get(shelter, inf) for shelter in shelters])

    # Robots are interchangeable. Any assignment of paths can be executed
    # with the same cost: whenever a path is blocked, move the robot closest
    # to its vacant destination first, exchanging identities as needed.
    dp = [inf] * (1 << len(shelters))
    dp[0] = 0
    for mask in range(len(dp)):
        robot = mask.bit_count()
        if robot == len(robots) or dp[mask] == inf:
            continue
        for shelter in range(len(shelters)):
            if not mask & (1 << shelter):
                next_mask = mask | (1 << shelter)
                dp[next_mask] = min(dp[next_mask], dp[mask] + distances[robot][shelter])
    if dp[-1] == inf:
        raise ValueError("Not all robots can reach shelters")
    return dp[-1]


def solve(text: str) -> int:
    return prod(minimum_instructions(region) for region in text.strip().split("\n\n"))


def broadcast_instructions(region: str) -> int:
    lines = region.splitlines()
    cells = {(r, c) for r, line in enumerate(lines) for c, ch in enumerate(line) if ch != "#"}
    starts = [(r, c) for r, line in enumerate(lines) for c, ch in enumerate(line) if ch == "@"]
    directions = ((-1, 0), (1, 0), (0, -1), (0, 1))
    machines = []
    for start in starts:
        component = {start}
        queue = [start]
        for r, c in queue:
            for dr, dc in directions:
                p = (r + dr, c + dc)
                if p in cells and p not in component:
                    component.add(p)
                    queue.append(p)
        if sum(lines[r][c] == "@" for r, c in component) != 1:
            raise ValueError("Broadcast solver requires isolated robots")
        goals = [p for p in component if lines[p[0]][p[1]] == "S"]
        if len(goals) != 1:
            raise ValueError("Broadcast solver requires one shelter per component")
        indexes = {p: i for i, p in enumerate(queue)}
        transitions = [
            [indexes.get((r + dr, c + dc), indexes[r, c]) for r, c in queue]
            for dr, dc in directions
        ]
        reverse = [[[] for _ in queue] for _ in directions]
        for d in range(4):
            for p, dest in enumerate(transitions[d]):
                reverse[d][dest].append(p)
        machines.append((transitions, reverse, indexes[goals[0]], len(queue)))

    # Reverse BFS gives exact distances for each pair of robots. The maximum
    # pair distance is an admissible and consistent heuristic for all robots.
    pairs = []
    unreachable = 0xFFFFFFFF
    for i, j in combinations(range(len(machines)), 2):
        _, rev_i, goal_i, size_i = machines[i]
        _, rev_j, goal_j, size_j = machines[j]
        distances = array("I", [unreachable]) * (size_i * size_j)
        goal = goal_i * size_j + goal_j
        distances[goal] = 0
        queue = deque([goal])
        while queue:
            state = queue.popleft()
            a, b = divmod(state, size_j)
            distance = distances[state] + 1
            for d in range(4):
                for x in rev_i[d][a]:
                    for y in rev_j[d][b]:
                        prev = x * size_j + y
                        if distances[prev] == unreachable:
                            distances[prev] = distance
                            queue.append(prev)
        pairs.append((i, j, size_j, distances))

    def heuristic(state):
        return max((dist[a * size + b] for i, j, size, dist in pairs
                    for a, b in [(state[i], state[j])]), default=0)

    start = (0,) * len(machines)
    goal = tuple(machine[2] for machine in machines)
    if len(machines) == 1:
        # A robot alone can be navigated with individual shortest paths.
        transitions, reverse, target, size = machines[0]
        distances = [-1] * size
        distances[target] = 0
        queue = deque([target])
        while queue:
            current = queue.popleft()
            for d in range(4):
                for previous in reverse[d][current]:
                    if distances[previous] == -1:
                        distances[previous] = distances[current] + 1
                        queue.append(previous)
        return distances[0]
    if len(machines) == 2:
        return heuristic(start)
    serial = count()
    heap = [(heuristic(start), 0, next(serial), start)]
    best = {start: 0}
    while heap:
        _, distance, _, state = heappop(heap)
        if best[state] != distance:
            continue
        if state == goal:
            return distance
        for d in range(4):
            nxt = tuple(machine[0][d][p] for machine, p in zip(machines, state))
            new_distance = distance + 1
            if new_distance < best.get(nxt, inf):
                h = heuristic(nxt)
                if h != unreachable:
                    best[nxt] = new_distance
                    heappush(heap, (new_distance + h, new_distance, next(serial), nxt))
    raise ValueError("No broadcast sequence reaches all shelters")


def solve_part2(text: str) -> int:
    return prod(broadcast_instructions(region) for region in text.strip().split("\n\n"))


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("inputs/day10/puzzle_input.txt")
    text = path.read_text()
    print("Part 1:", solve(text))
    print("Part 2:", solve_part2(text))
