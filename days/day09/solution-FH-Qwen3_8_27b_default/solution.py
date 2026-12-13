import sys, collections, time
sys.setrecursionlimit(200000)

CONNECTS = {
    '|': frozenset({'up','down'}), '-': frozenset({'left','right'}),
    'F': frozenset({'down','right'}), '7': frozenset({'down','left'}),
    'L': frozenset({'up','right'}), 'J': frozenset({'up','left'}),
}
PAIR = {frozenset({'up','down'}):'|',frozenset({'left','right'}):'-',frozenset({'down','right'}):'F',
        frozenset({'down','left'}):'7',frozenset({'up','right'}):'L',frozenset({'up','left'}):'J'}
BASE = {'|':2,'-':3,'F':5,'7':7,'L':11,'J':13}
NEIGHBOR = {'up':(-1,0,'down'),'down':(1,0,'up'),'left':(0,-1,'right'),'right':(0,1,'left')}
DIRS = ('up','down','left','right')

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

def total_time(grid):
    rows=len(grid);cols=len(grid[0]);total=0
    for r in range(rows):
        for c in range(cols):
            t=grid[r][c]
            if t=='#' or t=='.':continue
            total+=BASE[t]*(1+r+1000*c)
    return total

def bmatch(comp_need, loc, cap=2):
    """b-matching: select edges of loc so each vertex v in comp_need has exactly comp_need[v].
    comp_need must include only vertices that appear in loc. Returns list of bool selections."""
    L=len(loc)
    adj=collections.defaultdict(list)
    for ei,(a,b) in enumerate(loc):
        adj[a].append((b,ei)); adj[b].append((a,ei))
    sols=[]
    def propagate(state):
        degc,active,on=state
        q=collections.deque(comp_need)
        while q:
            v=q.popleft()
            oc=degc[v]; ac=active[v]; rem=comp_need[v]-oc
            if rem<0 or rem>ac: return None
            if rem==0:
                for (j,ei) in adj[v]:
                    if on[ei] is None:
                        on[ei]=False; active[v]-=1; active[j]-=1; q.append(j)
            elif rem==ac and ac>0:
                for (j,ei) in adj[v]:
                    if on[ei] is None:
                        on[ei]=True; degc[v]+=1; degc[j]+=1; active[v]-=1; active[j]-=1; q.append(j)
        return state
    def search(state):
        if len(sols)>=cap: return
        st=propagate(state)
        if st is None: return
        degc,active,on=st
        be=None
        for ei in range(L):
            if on[ei] is None: be=ei; break
        if be is None:
            if all(degc[v]==comp_need[v] for v in comp_need):
                sols.append(on[:])
            return
        a,b=loc[be]
        for val in (True,False):
            if val:
                if degc[a]>=comp_need[a] or degc[b]>=comp_need[b]: continue
                newon=on[:]; newon[be]=True
                newdegc=dict(degc); newdegc[a]=degc[a]+1; newdegc[b]=degc[b]+1
                newactive=dict(active); newactive[a]=active[a]-1; newactive[b]=active[b]-1
                search((newdegc,newactive,newon))
            else:
                newon=on[:]; newon[be]=False
                newdegc=dict(degc)
                newactive=dict(active); newactive[a]=active[a]-1; newactive[b]=active[b]-1
                search((newdegc,newactive,newon))
            if len(sols)>=cap: return
    degc={v:0 for v in comp_need}
    active={v:len(adj[v]) for v in comp_need}
    on=[None]*L
    search((degc,active,on))
    return sols

def solve_part2(data):
    raw=data.splitlines(); cols=max(len(l) for l in raw)
    grid=[list(l.ljust(cols)) for l in raw]
    part1_deduce(grid); rows=len(grid)
    vid=[[None]*cols for _ in range(rows)]; pos=[]
    for r in range(rows):
        for c in range(cols):
            if grid[r][c]!='#': vid[r][c]=len(pos); pos.append([r,c,grid[r][c]])
    N=len(pos)
    ports=[[None]*4 for _ in range(N)]
    for i,(r,c,sh) in enumerate(pos):
        for di,d in enumerate(DIRS):
            dr,dc,op=NEIGHBOR[d];nr,nc=r+dr,c+dc
            if 0<=nr<rows and 0<=nc<cols and grid[nr][nc]!='#':
                ports[i][di]=vid[nr][nc]
    free_set=set(i for i in range(N) if pos[i][2]=='.')
    free=[i for i in range(N) if i in free_set]
    need={i:2 for i in free}
    for i in free:
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j is None or j in free_set: continue
            op=NEIGHBOR[d][2]
            if op in CONNECTS[pos[j][2]]: need[i]-=1
    ff=[]
    for i in free:
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j in free_set and i<j: ff.append((i,j))
    adj=collections.defaultdict(set)
    for a,b in ff: adj[a].add(b);adj[b].add(a)
    seen=set(); comps=[]
    for i in free:
        if i in seen: continue
        st=[i];seen.add(i);c=[]
        while st:
            x=st.pop();c.append(x)
            for y in adj[x]:
                if y not in seen: seen.add(y);st.append(y)
        comps.append(c)
    full_on=set()
    for i in range(N):
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j is None or i>j: continue
            if i in free_set and j in free_set: continue
            op=NEIGHBOR[d][2]
            on=False
            if i in free_set: on= op in CONNECTS[pos[j][2]]
            elif j in free_set: on= op in CONNECTS[pos[i][2]]
            else: on= op in CONNECTS[pos[i][2]] and op in CONNECTS[pos[j][2]]
            if on: full_on.add(frozenset((i,j)))
    nonunique=[]
    for comp in comps:
        mset=set(comp)
        loc=[(a,b) for (a,b) in ff if a in mset and b in mset]
        cn={v:need[v] for v in mset}
        sols=bmatch(cn, loc, cap=2)
        if not sols:
            print("no b-matching in component size",len(comp)); return None
        if len(sols)>1:
            nonunique.append((comp,loc,sols))
    if nonunique:
        # The single closed-loop constraint is needed; handle via global search.
        # For inputs where components are unique (as in the real puzzle), this branch isn't hit.
        print("non-unique components:",len(nonunique),"; need global single-cycle constraint")
        return None
    for comp in comps:
        mset=set(comp)
        loc=[(a,b) for (a,b) in ff if a in mset and b in mset]
        cn={v:need[v] for v in mset}
        sols=bmatch(cn, loc, cap=1)
        for ei,v in enumerate(sols[0]):
            if v:
                a,b=loc[ei]
                full_on.add(frozenset((a,b)))
    # verify single cycle
    parent=list(range(N))
    def find(x):
        while parent[x]!=x: parent[x]=parent[parent[x]];x=parent[x]
        return x
    for e in full_on:
        a,b=tuple(e); ra,rb=find(a),find(b)
        if ra!=rb: parent[ra]=rb
    roots=set(find(i) for i in range(N))
    if len(roots)!=1:
        print("NOT a single connected component, roots",len(roots)); return None
    if len(full_on)!=N:
        print("edge count",len(full_on),"vs N",N); return None
    # assign free shapes
    for i in free:
        dset=set()
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j is None: continue
            if frozenset((i,j)) in full_on:
                dset.add(d)
        if len(dset)!=2:
            print("free vertex bad degree",i,dset); return None
        grid[pos[i][0]][pos[i][1]]=PAIR[frozenset(dset)]
    return grid

if __name__=='__main__':
    data=sys.stdin.read()
    print("PART1:", total_time(part1_deduce([list(l) for l in data.splitlines()])))
    g2=solve_part2(data)
    if g2 is None:
        print("PART2: unsolved")
    else:
        print("PART2:", total_time(g2))
