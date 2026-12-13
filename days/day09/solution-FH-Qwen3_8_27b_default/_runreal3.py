import sys, collections, time
sys.setrecursionlimit(1000000)
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
exec(src.split("if __name__")[0])

def solve(data, time_limit=600):
    raw=data.splitlines(); cols=max(len(l) for l in raw)
    grid=[list(l.ljust(cols)) for l in raw]
    part1_deduce(grid); rows=len(grid)
    vid=[[None]*cols for _ in range(rows)]; pos=[]
    for r in range(rows):
        for c in range(cols):
            if grid[r][c]!='#': vid[r][c]=len(pos); pos.append([r,c,grid[r][c]])
    N=len(pos); ports=[[None]*4 for _ in range(N)]
    for i,(r,c,sh) in enumerate(pos):
        for di,d in enumerate(DIRS):
            dr,dc,op=NEIGHBOR[d];nr,nc=r+dr,c+dc
            if 0<=nr<rows and 0<=nc<cols and grid[nr][nc]!='#': ports[i][di]=vid[nr][nc]
    free_set=set(i for i in range(N) if pos[i][2]=='.'); free=[i for i in range(N) if i in free_set]
    floc={i:k for k,i in enumerate(free)}; L=len(free)
    ff=[]
    for i in free:
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j in free_set and i<j: ff.append((i,j))
    M=len(ff)
    need_local=[2]*L
    for i in free:
        k=floc[i]
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j is None or j in free_set: continue
            op=NEIGHBOR[d][2]
            if op in CONNECTS[pos[j][2]]: need_local[k]-=1
    fadj=collections.defaultdict(list)
    for ei,(a,b) in enumerate(ff):
        fadj[floc[a]].append((floc[b],ei)); fadj[floc[b]].append((floc[a],ei))
    forced=[]
    for i in range(N):
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j is None or i>j: continue
            op=NEIGHBOR[d][2]
            if i in free_set and j in free_set: continue
            if i in free_set: on= op in CONNECTS[pos[j][2]]
            elif j in free_set: on= d in CONNECTS[pos[i][2]]
            else: on= (d in CONNECTS[pos[i][2]]) and (op in CONNECTS[pos[j][2]])
            if on: forced.append((i,j))
    result=[None]; nodes=[0]; t0=time.time()
    def propagate(dec):
        degf=[0]*L; active=[True]*M; d=dict(dec)
        for ei in range(M):
            if ei in dec:
                active[ei]=False
                if dec[ei]: a,b=ff[ei]; degf[floc[a]]+=1; degf[floc[b]]+=1
        wl=collections.deque(range(L))
        while wl:
            i=wl.popleft()
            oc=degf[i]; ac=sum(1 for (j,ei) in fadj[i] if active[ei]); rem=need_local[i]-oc
            if rem<0 or rem>ac: return ('contra',None)
            if rem==0:
                for (j,ei) in fadj[i]:
                    if active[ei]: active[ei]=False; d[ei]=False; wl.append(j)
            elif rem==ac and ac>0:
                for (j,ei) in fadj[i]:
                    if active[ei]: active[ei]=False; d[ei]=True; degf[i]+=1; degf[j]+=1; wl.append(j)
        for ei in range(M):
            if active[ei]: return ('incomplete',d)
        return ('ok',d)
    def check_cycle(d):
        p=list(range(N))
        def f(x):
            while p[x]!=x: p[x]=p[p[x]];x=p[x]
            return x
        for a,b in forced:
            ra,rb=f(a),f(b)
            if ra!=rb:p[ra]=rb
        oncount=len(forced)
        for ei in range(M):
            if d.get(ei):
                a,b=ff[ei];ra,rb=f(a),f(b)
                if ra!=rb:p[ra]=rb
                oncount+=1
        roots=len(set(f(i) for i in range(N)))
        return roots==1 and oncount==N
    def search(dec):
        if result[0] is not None: return
        if time.time()-t0>time_limit: result[0]='TIMEOUT'; return
        nodes[0]+=1
        st,d=propagate(dec)
        if st=='contra': return
        if st=='ok':
            if check_cycle(d): result[0]=d
            return
        be=None
        for ei in range(M):
            if ei not in d: be=ei; break
        if be is None: return
        search(dec | {be:True})
        if result[0] is not None: return
        search(dec | {be:False})
    search({})
    return result[0], nodes[0]

def finish(data, res):
    raw=data.splitlines(); cols=max(len(l) for l in raw); grid=[list(l.ljust(cols)) for l in raw]
    part1_deduce(grid); rows=len(grid)
    vid=[[None]*cols for _ in range(rows)]; pos=[]
    for r in range(rows):
        for c in range(cols):
            if grid[r][c]!='#': vid[r][c]=len(pos); pos.append([r,c,grid[r][c]])
    N=len(pos); ports=[[None]*4 for _ in range(N)]
    for i,(r,c,sh) in enumerate(pos):
        for di,d in enumerate(DIRS):
            dr,dc,op=NEIGHBOR[d];nr,nc=r+dr,c+dc
            if 0<=nr<rows and 0<=nc<cols and grid[nr][nc]!='#': ports[i][di]=vid[nr][nc]
    free_set=set(i for i in range(N) if pos[i][2]=='.'); free=[i for i in range(N) if i in free_set]
    ff=[]
    for i in free:
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j in free_set and i<j: ff.append((i,j))
    full_on=set()
    for i in range(N):
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j is None or i>j: continue
            op=NEIGHBOR[d][2]
            if i in free_set and j in free_set: continue
            if i in free_set: on=op in CONNECTS[pos[j][2]]
            elif j in free_set: on=d in CONNECTS[pos[i][2]]
            else: on=(d in CONNECTS[pos[i][2]]) and (op in CONNECTS[pos[j][2]])
            if on: full_on.add(frozenset((i,j)))
    for ei,v in res.items():
        if v: a,b=ff[ei]; full_on.add(frozenset((a,b)))
    for i in free:
        dset=set()
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j is None: continue
            if frozenset((i,j)) in full_on: dset.add(d)
        grid[pos[i][0]][pos[i][1]]=PAIR[frozenset(dset)]
    return grid

data=open('inputs/day09/puzzle_input.txt').read()
print('PART1:', total_time(part1_deduce([list(l) for l in data.splitlines()])))
t0=time.time()
res,nodes=solve(data, time_limit=600)
print('nodes',nodes,'time',round(time.time()-t0,2),'result',res if res is None else 'FOUND')
if res and res!='TIMEOUT':
    g=finish(data,res)
    print('PART2:', total_time(g))
elif res=='TIMEOUT':
    print('TIMEOUT - need better search')
