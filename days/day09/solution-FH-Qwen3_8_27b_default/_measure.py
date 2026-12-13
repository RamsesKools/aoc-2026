import sys
CONNECTS = {
    '|': frozenset({'up','down'}), '-': frozenset({'left','right'}),
    'F': frozenset({'down','right'}), '7': frozenset({'down','left'}),
    'L': frozenset({'up','right'}), 'J': frozenset({'up','left'}),
}
PAIR = {frozenset({'up','down'}):'|',frozenset({'left','right'}):'-',frozenset({'down','right'}):'F',
        frozenset({'down','left'}):'7',frozenset({'up','right'}):'L',frozenset({'up','left'}):'J'}
NEIGHBOR = {'up':(-1,0,'down'),'down':(1,0,'up'),'left':(0,-1,'right'),'right':(0,1,'left')}
DIRS=('up','down','left','right')

def part1_deduce(grid):
    rows=len(grid);cols=len(grid[0]);changed=True
    while changed:
        changed=False
        for r in range(rows):
            for c in range(cols):
                t=grid[r][c]
                if t!='.':continue
                C=set();D=set()
                for d in DIRS:
                    dr,dc,op=NEIGHBOR[d];nr,nc=r+dr,c+dc
                    if nr<0 or nr>=rows or nc<0 or nc>=cols: D.add(d);continue
                    nt=grid[nr][nc]
                    if nt=='#':D.add(d)
                    elif nt=='.':continue
                    else:
                        if op in CONNECTS[nt]:C.add(d)
                        else:D.add(d)
                if len(C)==2 or len(D)==2:
                    conn=C if len(C)==2 else set(DIRS)-D
                    grid[r][c]=PAIR[frozenset(conn)];changed=True
    return grid

def analyze(data):
    raw=data.splitlines(); cols=max(len(l) for l in raw); grid=[list(l.ljust(cols)) for l in raw]
    part1_deduce(grid)
    rows=len(grid)
    id=[[None]*cols for _ in range(rows)];pos=[]
    for r in range(rows):
        for c in range(cols):
            if grid[r][c]!='#':
                id[r][c]=len(pos);pos.append([r,c,grid[r][c]])
    N=len(pos)
    ports=[[None]*4 for _ in range(N)]
    for i,(r,c,sh) in enumerate(pos):
        for di,d in enumerate(DIRS):
            dr,dc,op=NEIGHBOR[d];nr,nc=r+dr,c+dc
            if 0<=nr<rows and 0<=nc<cols and grid[nr][nc]!='#':
                ports[i][di]=id[nr][nc]
    free_set=set(i for i in range(N) if pos[i][2]=='.')
    free=[i for i in free_set]
    # forced_on count per free vertex, and free-free edges
    import collections
    need={i:2 for i in free}
    fvedges=collections.defaultdict(list)  # vertex -> list of (other, edgeid)
    ff_edges=[]
    for i,(r,c,sh) in enumerate(pos):
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j is None: continue
            if i<j:
                if i in free_set and j in free_set:
                    ei=len(ff_edges); ff_edges.append((i,j)); fvedges[i].append((j,ei)); fvedges[j].append((i,ei))
                elif i in free_set and j not in free_set:
                    # fixed neighbor j forces this edge based on j's shape
                    # j connects toward i? direction from j to i is opposite of d
                    op=NEIGHBOR[d][2]
                    if op in CONNECTS[pos[j][2]]:
                        need[i]-=1
                elif j in free_set and i not in free_set:
                    op=NEIGHBOR[d][2]
                    if op in CONNECTS[pos[i][2]]:
                        need[j]-=1
    avail={i:len(fvedges[i]) for i in free}
    # pure propagation
    from collections import deque
    q=deque()
    for i in free:
        if need[i]==0 or need[i]==avail[i]: q.append(i)
    decided={e:None for e in range(len(ff_edges))}
    active=set(range(len(ff_edges)))
    bad=False
    while q:
        i=q.popleft()
        if need[i]<0 or need[i]>avail[i]: bad=True; break
        if need[i]==0 or need[i]==avail[i]:
            val = (need[i]==0)  # if need==0 all OFF; if need==avail all ON -> decide off if need==0
            decide_off = (need[i]==0)
            for (j,ei) in fvedges[i]:
                if ei in active:
                    active.remove(ei); decided[ei]=False if decide_off else True
                    need[i]+= 1 if not decide_off else 0  # hmm careful
                    # recompute simply: when we decide an edge off, avail decreases; when on, need and avail decrease
            # recompute by recounting active
            active_left=[ei for (_,ei) in fvedges[i] if ei in active]
            avail[i]=len(active_left)
            on_left=sum(1 for (j,ei) in fvedges[i] if ei not in active and decided[ei]==True)
            need[i]=2 - on_left
            if need[i]==0 or need[i]==avail[i]: q.append(i)
    return grid, rows, cols, id, pos, N, ff_edges, decided, active, need, avail, free

# Test on examples
ex1="""...#..
......
F...F.
L..7..
......
...#.."""
ex3="""..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
.........."""

for name,ex in [('ex1',ex1),('ex3',ex3)]:
    grid,rows,cols,id,pos,N,ff_edges,decided,active,need,avail,free=analyze(ex)
    print(name,'N',N,'free',len(free),'ff_edges',len(ff_edges),'undetermined',len(active),'bad?',any(v is None for v in decided.values()))
    # show undetermined
    if active:
        print('  undetermined edges:', [ (pos[a][:2],pos[b][:2]) for (a,b) in [ff_edges[e] for e in active] ][:10])
