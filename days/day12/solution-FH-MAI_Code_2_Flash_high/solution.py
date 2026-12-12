import heapq
import re
from pathlib import Path

BASE = 19
DEPTH = 9

root = Path(__file__).resolve().parents[3]
text = (root / 'inputs/day12/puzzle_input.txt').read_text()

rooms = {}
for part in re.split(r'\n\n(?=Room ")', text.strip()):
    m = re.match(r'Room "([^"]+)":\n(.*)', part, re.S)
    if not m:
        continue
    name = m.group(1)
    rec_text, mud_text = re.split(r'\n\n', m.group(2).strip())
    rooms[name] = (rec_text.splitlines(), mud_text.splitlines())

# Portal indices: 0=N, 1=E, 2=S, 3=W.
def base_dist(mud):
    h = len(mud)
    w = len(mud[0])
    portals = [(0, w//2), (h//2, w-1), (h-1, w//2), (h//2, 0)]
    answer = [[0]*4 for _ in range(4)]
    for i, (cy, cx) in enumerate(portals):
        dist = [[-1]*w for _ in range(h)]
        dist[cy][cx] = 0
        q = [(0, cy, cx)]
        seen = 0
        while q:
            d, y, x = q.pop()
            # Stack-based Dijkstra is fine for this unweighted graph.
            for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
                ny, nx = y+dy, x+dx
                if 0 <= ny < h and 0 <= nx < w and mud[ny][nx] == '.' and dist[ny][nx] == -1:
                    dist[ny][nx] = d+1
                    q.append((d+1, ny, nx))
        for j, (py, px) in enumerate(portals):
            answer[i][j] = dist[py][px]
    return answer

# Build the four-portal shortest-distance matrix for every room name at each level.
room_names = sorted(rooms)
levels = [[] for _ in range(DEPTH + 1)]
for name in room_names:
    levels[0].append(base_dist(rooms[name][1]))
levels[0] = dict(zip(room_names, levels[0]))

# Compose a recursive room from its 19x19 map of one-level-smaller rooms.
for depth in range(1, DEPTH + 1):
    result = {}
    for name in room_names:
        rec = rooms[name][0]
        graph = [[] for _ in range(BASE*BASE*4)]

        def node(i, j, side):
            return (i*BASE+j)*4 + side

        # Internal portal pairs and edges across adjacent macro-tiles.
        for i in range(BASE):
            for j in range(BASE):
                sub = levels[depth-1][rec[i][j]]
                base_node = (i*BASE+j)*4
                for a in range(4):
                    for b in range(4):
                        d = sub[a][b]
                        if d >= 0:
                            graph[base_node+a].append((base_node+b, d))
            for j in range(BASE-1):
                left = (i*BASE+j)*4
                right = (i*BASE+j+1)*4
                graph[left+1].append((right+3, 1))
                graph[right+3].append((left+1, 1))
        for i in range(BASE-1):
            for j in range(BASE):
                top = (i*BASE+j)*4
                bottom = ((i+1)*BASE+j)*4
                graph[top+2].append((bottom+0, 1))
                graph[bottom+0].append((top+2, 1))

        answer = [[0]*4 for _ in range(4)]
        outer = [
            node(0, BASE//2, 0),
            node(BASE//2, BASE-1, 1),
            node(BASE-1, BASE//2, 2),
            node(BASE//2, 0, 3),
        ]
        for s, source in enumerate(outer):
            dist = [1 << 60]*len(graph)
            dist[source] = 0
            q = [(0, source)]
            while q:
                d, u = heapq.heappop(q)
                if d != dist[u]:
                    continue
                for v, w in graph[u]:
                    nd = d+w
                    if nd < dist[v]:
                        dist[v] = nd
                        heapq.heappush(q, (nd, v))
            for t, target in enumerate(outer):
                answer[s][t] = dist[target] if dist[target] < (1 << 60) else -1
        result[name] = answer
    levels[depth] = result

final = levels[DEPTH]['T']
print(final[3][1])
