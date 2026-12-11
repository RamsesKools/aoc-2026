from collections import deque
import math

def parse_regions(text):
    return [r.splitlines() for r in text.strip().split('\n\n') if r.strip()]

def bfs_distances(grid, start):
    R, C = len(grid), len(grid[0])
    dist = {start: 0}
    q = deque([start])
    while q:
        r, c = q.popleft()
        d = dist[(r, c)]
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < R and 0 <= nc < C and grid[nr][nc] != '#' and (nr, nc) not in dist:
                dist[(nr, nc)] = d + 1
                q.append((nr, nc))
    return dist

def min_cost_matching(cost_matrix):
    n = len(cost_matrix)
    # Held-Karp / DP over bitmask of assigned shelters
    # Since n <= 12, 2^12 = 4096, very fast!
    INF = 10**9
    dp = [INF] * (1 << n)
    dp[0] = 0
    for mask in range(1 << n):
        i = mask.bit_count()
        if i >= n:
            continue
        cur = dp[mask]
        if cur >= INF:
            continue
        for j in range(n):
            if not (mask & (1 << j)):
                nxt = mask | (1 << j)
                val = cur + cost_matrix[i][j]
                if val < dp[nxt]:
                    dp[nxt] = val
    return dp[(1 << n) - 1]

def solve_region_matching(grid):
    robots = []
    shelters = []
    for r, line in enumerate(grid):
        for c, ch in enumerate(line):
            if ch == '@':
                robots.append((r, c))
            elif ch == 'S':
                shelters.append((r, c))
    n = len(robots)
    INF = 10**9
    cost = [[INF] * n for _ in range(n)]
    for i, rob in enumerate(robots):
        dists = bfs_distances(grid, rob)
        for j, sh in enumerate(shelters):
            if sh in dists:
                cost[i][j] = dists[sh]
    return min_cost_matching(cost)

if __name__ == '__main__':
    example = """###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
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
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################"""
    regions = parse_regions(example)
    ans = 1
    for idx, reg in enumerate(regions):
        res = solve_region_matching(reg)
        print(f"Example region {idx}: {res}")
        ans *= res
    print(f"Example product: {ans}")
import heapq

def solve_region_broadcast(grid):
    R, C = len(grid), len(grid[0])
    robots = []
    shelters = []
    for r, line in enumerate(grid):
        for c, ch in enumerate(line):
            if ch == '@':
                robots.append((r, c))
            elif ch == 'S':
                shelters.append((r, c))
    
    k = len(robots)
    # Precompute distance from each robot's shelter (assuming 1-to-1 isolated, or min dist to any shelter)
    # To be completely general even if not isolated, we can use min dist to any shelter,
    # and if isolated, each robot has its own shelter.
    dist_to_shelter = []
    for i in range(k):
        # BFS from all shelters reachable by robot i
        # Actually, just BFS from each shelter or from robot i's component
        d_rob = bfs_distances(grid, robots[i])
        my_shelters = [s for s in shelters if s in d_rob]
        # Multi-source BFS from my_shelters
        dist = {}
        q = deque()
        for s in my_shelters:
            dist[s] = 0
            q.append(s)
        while q:
            r, c = q.popleft()
            d = dist[(r, c)]
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nr, nc = r + dr, c + dc
                if 0 <= nr < R and 0 <= nc < C and grid[nr][nc] != '#' and (nr, nc) not in dist:
                    dist[(nr, nc)] = d + 1
                    q.append((nr, nc))
        dist_to_shelter.append(dist)
    
    shelter_set = set(shelters)
    start_state = tuple(robots)
    
    def heuristic(state):
        return max(dist_to_shelter[i][state[i]] for i in range(k))
    
    # A* search
    h0 = heuristic(start_state)
    pq = [(h0, 0, start_state)]
    best_g = {start_state: 0}
    
    dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    
    while pq:
        f, g, state = heapq.heappop(pq)
        if g > best_g.get(state, 10**9):
            continue
        if all(state[i] in shelter_set for i in range(k)):
            return g
        
        ng = g + 1
        for dr, dc in dirs:
            nxt = []
            for r, c in state:
                nr, nc = r + dr, c + dc
                if 0 <= nr < R and 0 <= nc < C and grid[nr][nc] != '#':
                    nxt.append((nr, nc))
                else:
                    nxt.append((r, c))
            nxt_state = tuple(nxt)
            if ng < best_g.get(nxt_state, 10**9):
                best_g[nxt_state] = ng
                h = heuristic(nxt_state)
                heapq.heappush(pq, (ng + h, ng, nxt_state))
    return -1
