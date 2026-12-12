from collections import deque
from pathlib import Path
import heapq
import re

INPUT = Path(__file__).resolve().parents[3] / "inputs/day12/puzzle_input.txt"
PORTS = "NESW"
DELTA = {"N": (-1, 0), "E": (0, 1), "S": (1, 0), "W": (0, -1)}
OPPOSITE = {"N": "S", "S": "N", "E": "W", "W": "E"}


def parse(text):
    chunks = re.split(r'\n\s*\n(?=Room )', text.strip())
    recursive, mundane = {}, {}
    for chunk in chunks:
        lines = chunk.splitlines()
        name = re.fullmatch(r'Room "(.)":', lines[0]).group(1)
        sep = next(i for i, line in enumerate(lines) if line.startswith("#"))
        recursive[name] = [line for line in lines[1:sep] if line.strip()]
        mundane[name] = [line for line in lines[sep:] if line.strip()]
    return recursive, mundane


def base_matrix(grid):
    h, w = len(grid), len(grid[0])
    starts = {"N": (0, w // 2), "E": (h // 2, w - 1),
              "S": (h - 1, w // 2), "W": (h // 2, 0)}
    dists = {}
    for p, start in starts.items():
        dist = {start: 0}
        q = deque([start])
        while q:
            r, c = q.popleft()
            for dr, dc in DELTA.values():
                nr, nc = r + dr, c + dc
                if 0 <= nr < h and 0 <= nc < w and grid[nr][nc] == "." and (nr, nc) not in dist:
                    dist[nr, nc] = dist[r, c] + 1
                    q.append((nr, nc))
        dists[p] = dist
    return tuple(tuple(dists[p].get(starts[q], 10**30) for q in PORTS) for p in PORTS)


def compose(symbol_grid, matrices):
    n = len(symbol_grid)
    # Each child room has four entrance nodes, connected by its current distance matrix.
    count = n * n * 4
    adj = [[] for _ in range(count)]
    idx = lambda r, c, p: (r * n + c) * 4 + PORTS.index(p)
    for r in range(n):
        for c in range(n):
            mat = matrices[symbol_grid[r][c]]
            for i, p in enumerate(PORTS):
                for j, q in enumerate(PORTS):
                    if mat[i][j] < 10**30:
                        adj[idx(r,c,p)].append((idx(r,c,q), mat[i][j]))
            for p, (dr,dc) in DELTA.items():
                nr,nc=r+dr,c+dc
                if 0 <= nr < n and 0 <= nc < n:
                    a,b=idx(r,c,p),idx(nr,nc,OPPOSITE[p])
                    adj[a].append((b,1))
    # For each parent boundary port, its coordinate is the corresponding outer child port.
    edge = {"N": [(0,c,"N") for c in range(n)], "S": [(n-1,c,"S") for c in range(n)],
            "W": [(r,0,"W") for r in range(n)], "E": [(r,n-1,"E") for r in range(n)]}
    result = [[10**30]*4 for _ in range(4)]
    for i,p in enumerate(PORTS):
        sources = [idx(*v) for v in edge[p]]
        dist = [10**30]*count
        heap=[]
        for s in sources:
            dist[s]=0; heapq.heappush(heap,(0,s))
        while heap:
            d,u=heapq.heappop(heap)
            if d != dist[u]: continue
            for v,cost in adj[u]:
                nd=d+cost
                if nd<dist[v]:
                    dist[v]=nd; heapq.heappush(heap,(nd,v))
        for j,q in enumerate(PORTS):
            result[i][j]=min(dist[idx(*v)] for v in edge[q])
    return tuple(tuple(row) for row in result)


def shortest_across(grid, matrices):
    n=len(grid)
    # Compose M through eight recursive expansions, then use its matrix for across-room traversal.
    mat=matrices["M"]
    # For a full workshop, start/end any openings on outer boundary of expanded M.
    return min(mat[PORTS.index("W")][PORTS.index("E")], 10**30)


def main():
    recursive, mundane=parse(INPUT.read_text())
    matrices={name:base_matrix(grid) for name,grid in mundane.items()}
    # Each expansion substitutes recursive room layouts for their symbols.
    for _ in range(9):
        matrices={name:compose(grid,matrices) for name,grid in recursive.items()}
    print(matrices["T"][PORTS.index("W")][PORTS.index("E")])

if __name__ == "__main__":
    main()
