from collections import deque
from heapq import heappop, heappush
from pathlib import Path


MOVES = ((1, 0), (-1, 0), (0, 1), (0, -1))


def parse_regions(text):
    return [region.splitlines() for region in text.strip().split("\n\n")]


def minimum_instructions(grid):
    height, width = len(grid), len(grid[0])
    robots = []
    shelters = []
    for r, row in enumerate(grid):
        for c, tile in enumerate(row):
            if tile == "@":
                robots.append((r, c))
            elif tile == "S":
                shelters.append((r, c))

    if len(robots) != len(shelters):
        raise ValueError("Every robot must have a distinct shelter")

    costs = []
    for start in robots:
        distances = {start: 0}
        queue = deque([start])
        while queue:
            r, c = queue.popleft()
            for dr, dc in MOVES:
                nxt = (r + dr, c + dc)
                nr, nc = nxt
                if (0 <= nr < height and 0 <= nc < width
                        and grid[nr][nc] in ".@S" and nxt not in distances):
                    distances[nxt] = distances[(r, c)] + 1
                    queue.append(nxt)
        costs.append([distances.get(shelter, 10**9) for shelter in shelters])

    # Bitmask dynamic programming: after each robot, record the cheapest
    # total for every set of shelters already assigned.
    best = {0: 0}
    for robot_costs in costs:
        updated = {}
        for used, total in best.items():
            for shelter, distance in enumerate(robot_costs):
                bit = 1 << shelter
                if not used & bit:
                    new_used = used | bit
                    candidate = total + distance
                    if candidate < updated.get(new_used, 10**9):
                        updated[new_used] = candidate
        best = updated
    answer = best.get((1 << len(shelters)) - 1)
    if answer is None or answer >= 10**9:
        raise ValueError("No valid robot-to-shelter assignment")
    return answer


def minimum_broadcast_instructions(grid):
    height, width = len(grid), len(grid[0])
    open_cells = set()
    starts = []
    shelters = []
    for r, row in enumerate(grid):
        for c, tile in enumerate(row):
            if tile in ".@S":
                open_cells.add((r, c))
            if tile == "@":
                starts.append((r, c))
            elif tile == "S":
                shelters.append((r, c))

    if len(starts) != len(shelters):
        raise ValueError("Every robot must have a distinct shelter")
    start = tuple(sorted(starts))
    goal = tuple(sorted(shelters))
    shelter_distances = []
    for shelter in shelters:
        distances = {shelter: 0}
        queue = deque([shelter])
        while queue:
            r, c = queue.popleft()
            for dr, dc in MOVES:
                neighbor = (r + dr, c + dc)
                if neighbor in open_cells and neighbor not in distances:
                    distances[neighbor] = distances[(r, c)] + 1
                    queue.append(neighbor)
        shelter_distances.append(distances)

    def heuristic(state):
        # Minimum possible maximum travel distance among one-to-one assignments.
        matrix = [[distances.get(position, height * width + 1)
                   for distances in shelter_distances] for position in state]
        thresholds = sorted({value for row in matrix for value in row})

        def can_match(max_distance):
            assigned_robot = [-1] * len(shelters)

            def augment(robot, seen):
                for shelter, distance in enumerate(matrix[robot]):
                    if distance <= max_distance and not seen[shelter]:
                        seen[shelter] = True
                        if assigned_robot[shelter] == -1 or augment(assigned_robot[shelter], seen):
                            assigned_robot[shelter] = robot
                            return True
                return False

            return all(augment(robot, [False] * len(shelters))
                       for robot in range(len(state)))

        low, high = 0, len(thresholds) - 1
        while low < high:
            middle = (low + high) // 2
            if can_match(thresholds[middle]):
                high = middle
            else:
                low = middle + 1
        return thresholds[low]

    def move(state, dr, dc):
        occupied = set(state)
        can_move = {}
        # Process robots from front to back so a robot may follow a moving one.
        for r, c in sorted(state, key=lambda p: -(p[0] * dr + p[1] * dc)):
            destination = (r + dr, c + dc)
            if destination not in open_cells:
                can_move[(r, c)] = False
            elif destination not in occupied:
                can_move[(r, c)] = True
            else:
                can_move[(r, c)] = can_move[destination]
        return tuple(sorted(
            (r + dr, c + dc) if can_move[(r, c)] else (r, c)
            for r, c in state
        ))

    initial_h = heuristic(start)
    frontier = [(initial_h, 0, start)]
    best_distance = {start: 0}
    while frontier:
        _, distance, state = heappop(frontier)
        if best_distance[state] != distance:
            continue
        if state == goal:
            return distance
        for dr, dc in MOVES:
            next_state = move(state, dr, dc)
            next_distance = distance + 1
            if next_distance < best_distance.get(next_state, 10**9):
                best_distance[next_state] = next_distance
                estimate = heuristic(next_state)
                heappush(frontier, (next_distance + estimate, next_distance, next_state))
    raise ValueError("Shelter arrangement is unreachable in broadcast mode")


def solve(text, mode="individual"):
    regions = parse_regions(text)
    if mode == "broadcast":
        return [minimum_broadcast_instructions(region) for region in regions]
    return [minimum_instructions(region) for region in regions]


def main():
    input_path = Path(__file__).resolve().parents[3] / "inputs/day10/puzzle_input.txt"
    values = solve(input_path.read_text(), mode="broadcast")
    product = 1
    for value in values:
        product *= value
    print("Region minimums:", *values)
    print("Product:", product)


if __name__ == "__main__":
    main()
