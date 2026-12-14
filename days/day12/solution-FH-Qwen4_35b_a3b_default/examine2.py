import re
from collections import deque

def parse_rooms(text):
    rooms = {}
    order = []
    lines = text.split('\n')
    i = 0
    while i < len(lines):
        m = re.match(r'^Room "(.)":$', lines[i])
        if m:
            cur = m.group(1); order.append(cur); i += 1
            while i < len(lines) and not lines[i].strip(): i += 1
            gl = []
            while i < len(lines) and lines[i].strip():
                gl.append(lines[i]); i += 1
            while i < len(lines) and not lines[i].strip(): i += 1
            ml = []
            while i < len(lines) and lines[i].strip():
                ml.append(lines[i]); i += 1
            rooms[cur] = {'g': gl, 'm': ml}
        else:
            i += 1
    return rooms, order

txt = open('inputs/day12/puzzle_input.txt').read()
rooms, order = parse_rooms(txt)

def analyze(c):
    ml = rooms[c]['m']; H = len(ml)
    doors = {'N': (0, H//2), 'S': (H-1, H//2), 'W': (H//2, 0), 'E': (H//2, H-1)}
    # BFS from each door over '.' cells
    dist = {}
    for dn,(r,cc) in doors.items():
        assert ml[r][cc] == '.', (c, dn)
        d = {(r,cc):0}
        dq = deque([(r,cc)])
        while dq:
            y,x = dq.popleft()
            for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
                ny,nx = y+dy, x+dx
                if 0<=ny<H and 0<=nx<H and ml[ny][nx]=='.' and (ny,nx) not in d:
                    d[(ny,nx)] = d[(y,x)]+1
                    dq.append((ny,nx))
        dist[dn] = d
    comps = {}
    for dn,(r,cc) in doors.items():
        key = None
        for o,(rr,ccc) in dist.items() if False else []:
            pass
        comps[dn] = None
    # label components
    comp = {}
    cid = 0
    seen=set()
    for r in range(H):
        for cc in range(H):
            if ml[r][cc]=='.' and (r,cc) not in seen:
                dq=deque([(r,cc)]); seen.add((r,cc)); comp[(r,cc)]=cid
                while dq:
                    y,x=dq.popleft()
                    for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
                        ny,nx=y+dy,x+dx
                        if 0<=ny<H and 0<=nx<H and ml[ny][nx]=='.' and (ny,nx) not in seen:
                            seen.add((ny,nx)); comp[(ny,nx)]=cid; dq.append((ny,nx))
                cid+=1
    return dist, comp, doors, cid

for c in order:
    dist, comp, doors, ncomp = analyze(c)
    # for each pair of doors: component ids
    compids = {dn: comp[p] for dn,p in doors.items()}
    # distances between door pairs
    pairs = {}
    for a in doors:
        for b in doors:
            if a<b:
                d = dist[a]
                pb = doors[b]
                pairs[a+b] = d.get(pb, 'X')
    print(c, 'ncomp', ncomp, 'compids', compids, pairs)
