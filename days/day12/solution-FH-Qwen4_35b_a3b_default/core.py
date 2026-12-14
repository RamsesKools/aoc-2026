"""Core: parse rooms, expand, internal door distances, contracted shortest path."""
import heapq
from collections import deque

def parse_rooms(text):
    rooms = {}
    lines = text.split('\n')
    i = 0
    while i < len(lines):
        if lines[i].startswith('Room "') and lines[i].endswith('":'):
            cur = lines[i][6]
            i += 1
            while i < len(lines) and not lines[i].strip():
                i += 1
            gl = []
            while i < len(lines) and lines[i].strip():
                gl.append(lines[i]); i += 1
            while i < len(lines) and not lines[i].strip():
                i += 1
            ml = []
            while i < len(lines) and lines[i].strip():
                ml.append(lines[i]); i += 1
            rooms[cur] = {'g': gl, 'm': ml}
        else:
            i += 1
    return rooms

def expand(grid, rooms, n):
    """grid: list of rows (strings or lists) of room letters. Apply n expansions."""
    grid = [list(row) if isinstance(row, str) else list(row) for row in grid]
    for _ in range(n):
        out = []
        width = len(rooms[grid[0][0]]['g'][0])
        h = len(rooms[grid[0][0]]['g'])
        for row in grid:
            pieces = [rooms[ch]['g'] for ch in row]
            for r in range(h):
                out.append(''.join(p[r] for p in pieces))
        grid = out
    return grid

def mundane(grid, rooms):
    out = []
    for row in grid:
        tiles = [rooms[ch]['m'] for ch in row]
        h = len(tiles[0])
        for r in range(h):
            out.append(''.join(t[r] for t in tiles))
    return out

# ports: 0=W 1=E 2=N 3=S
def internal(rooms):
    res = {}
    for ch, r in rooms.items():
        m = r['m']; H = len(m)
        doors = [(H//2, 0), (H//2, H-1), (0, H//2), (H-1, H//2)]
        M = [[-1]*4 for _ in range(4)]
        for i, (sr, sc) in enumerate(doors):
            assert m[sr][sc] == '.', f"door {ch} port {i} not open"
            dist = [[-1]*H for _ in range(H)]
            dist[sr][sc] = 0
            dq = deque([(sr, sc)])
            while dq:
                y, x = dq.popleft()
                for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
                    ny, nx = y+dy, x+dx
                    if 0 <= ny < H and 0 <= nx < H and m[ny][nx] == '.' and dist[ny][nx] < 0:
                        dist[ny][nx] = dist[y][x]+1
                        dq.append((ny, nx))
            for j, (tr, tc) in enumerate(doors):
                M[i][j] = dist[tr][tc]
        res[ch] = M
    return res

def solve_contracted(rooms, grid, M=None):
    """Shortest path (in steps) from any open cell of the leftmost column
    to any open cell of the rightmost column of the mundane rendering of `grid`.

    Nodes are (tile, port). tile index = r*C + c over the letter grid.
    Start: W-port (0) of every tile in letter-column 0, distance 0.
    Goal:  E-port (1) of any tile in letter-column C-1.
    Intra-tile: port i -> port j cost M[room][i][j] (>=0, -1 = unreachable).
    Inter-tile: crossing a shared wall (E<->W, N<->S) costs 1 step.
    """
    R = len(grid); C = len(grid[0])
    if M is None:
        M = internal(rooms)
    INF = float('inf')
    n = R * C * 4
    dist = [INF] * n
    dq = []
    for r in range(R):
        node = (r * C) * 4 + 0
        dist[node] = 0
        heapq.heappush(dq, (0, node))
    best = INF
    while dq:
        d, u = heapq.heappop(dq)
        if d > dist[u]:
            continue
        tile = u >> 2
        p = u & 3
        r = tile // C
        c = tile % C
        # goal check
        if p == 1 and c == C - 1:
            best = d
            break
        base = tile << 2
        Mm = M[grid[r][c]]
        for q in range(4):
            w = Mm[p][q]
            if w >= 0:
                v = base + q
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    heapq.heappush(dq, (nd, v))
        # inter-tile crossings cost 1
        tgt = None
        if p == 0 and c > 0:      # W door -> E door of left neighbour
            tgt = base - 4 + 1
        elif p == 1 and c < C-1:  # E door -> W door of right neighbour
            tgt = base + 4 + 0
        elif p == 2 and r > 0:    # N door -> S door of upper neighbour
            tgt = base - 4*C + 3
        elif p == 3 and r < R-1:  # S door -> N door of lower neighbour
            tgt = base + 4*C + 2
        if tgt is not None:
            nd = d + 1
            if nd < dist[tgt]:
                dist[tgt] = nd
                heapq.heappush(dq, (nd, tgt))
    return best
