from collections import deque
from pathlib import Path

DIRECTIONS = ((-1, 0, 'U'), (1, 0, 'D'), (0, -1, 'L'), (0, 1, 'R'))


def open_component(grid, start):
    component = {start}
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        for dr, dc, _ in DIRECTIONS:
            point = (r + dr, c + dc)
            nr, nc = point
            if (0 <= nr < len(grid) and 0 <= nc < len(grid[nr])
                    and grid[nr][nc] != '#' and point not in component):
                component.add(point)
                queue.append(point)
    return component


def shortest_in_component(grid, component, start, goal):
    queue = deque([start])
    distance = {start: 0}
    while queue:
        r, c = queue.popleft()
        if (r, c) == goal:
            return distance[(r, c)]
        for dr, dc, _ in DIRECTIONS:
            point = (r + dr, c + dc)
            if point in component and point not in distance:
                distance[point] = distance[(r, c)] + 1
                queue.append(point)
    raise ValueError("Robot and shelter are in different components")


def broadcast_bfs(region):
    grid = region.strip().splitlines()
    starts = tuple(sorted(
        (r, c)
        for r, row in enumerate(grid)
        for c, tile in enumerate(row)
        if tile == '@'
    ))
    shelters = {
        (r, c)
        for r, row in enumerate(grid)
        for c, tile in enumerate(row)
        if tile == 'S'
    }

    queue = deque([starts])
    distance = {starts: 0}
    while queue:
        state = queue.popleft()
        if set(state) <= shelters:
            return distance[state]

        for dr, dc, _ in DIRECTIONS:
            moved = []
            for r, c in state:
                nr, nc = r + dr, c + dc
                if (0 <= nr < len(grid) and 0 <= nc < len(grid[nr])
                        and grid[nr][nc] != '#'):
                    moved.append((nr, nc))
                else:
                    moved.append((r, c))
            moved = tuple(sorted(moved))

            if len(set(moved)) != len(moved):
                continue
            if moved not in distance:
                distance[moved] = distance[state] + 1
                queue.append(moved)

    raise ValueError("No broadcast instruction sequence reaches the shelters")


def minimum_region_cost(region):
    return broadcast_astar(region)


def solve(text):
    product = 1
    for region in text.strip().split("\n\n"):
        product *= minimum_region_cost(region)
    return product


from heapq import heappush, heappop

def component(grid, start):
    seen = {start}
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        for dr, dc, _ in DIRECTIONS:
            point = (r + dr, c + dc)
            if (0 <= point[0] < len(grid) and 0 <= point[1] < len(grid[point[0]])
                    and grid[point[0]][point[1]] != '#' and point not in seen):
                seen.add(point)
                queue.append(point)
    return seen

def broadcast_astar(region):
    grid = region.strip().splitlines()
    robots = tuple(sorted((r, c) for r, row in enumerate(grid) for c, tile in enumerate(row) if tile == '@'))
    unseen = {(r, c) for r, row in enumerate(grid) for c, tile in enumerate(row) if tile != '#'}
    components = []
    while unseen:
        seed = unseen.pop()
        co = component(grid, seed)
        unseen -= co
        rs = [p for p in co if grid[p[0]][p[1]] == '@']
        ss = [p for p in co if grid[p[0]][p[1]] == 'S']
        if rs or ss:
            components.append((co, rs[0], ss[0]))
    components.sort(key=lambda item: item[1])
    starts = tuple(sr for _, sr, _ in components)
    goals = tuple(sh for _, _, sh in components)

    distances = []
    for co, _, goal in components:
        distance = {goal: 0}
        queue = deque([goal])
        while queue:
            r, c = queue.popleft()
            for dr, dc, _ in DIRECTIONS:
                point = (r + dr, c + dc)
                if point in co and point not in distance:
                    distance[point] = distance[(r, c)] + 1
                    queue.append(point)
        distances.append(distance)

    def heuristic(state):
        return max(distances[i].get(state[i], 10**9) for i in range(len(state)))

    pq = []
    heappush(pq, (heuristic(starts), 0, starts))
    best = {starts: 0}
    while pq:
        _, cost, state = heappop(pq)
        if cost != best.get(state):
            continue
        if state == goals:
            return cost
        for dr, dc, _ in DIRECTIONS:
            moved = tuple(
                next_point if next_point in components[i][0] else point
                for i, point in enumerate(state)
                for next_point in [(point[0] + dr, point[1] + dc)]
            )
            next_cost = cost + 1
            if next_cost < best.get(moved, 10**9):
                best[moved] = next_cost
                estimated = heuristic(moved)
                if estimated < 10**9:
                    heappush(pq, (next_cost + estimated, next_cost, moved))
    raise ValueError("No broadcast instruction sequence reaches the shelters")


SAMPLE = """###################
#@#...#@....#@....#
#.#.#.#.###.#.####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#. #
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################"""


if __name__ == "__main__":
    regions = [region.strip() for region in SAMPLE.split("\n\n")]
    sample_costs = [minimum_region_cost(region) for region in regions]
    print("sample region costs:", sample_costs)
    assert sample_costs == [21, 16, 34], sample_costs

    input_path = Path(__file__).resolve().parents[3] / "inputs" / "day10" / "puzzle_input.txt"
    answer = solve(input_path.read_text())
    print("puzzle answer:", answer)
