import sys, collections, time
sys.setrecursionlimit(1000000)
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)

def solve_global(data, time_limit=60):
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
    floc={i:k for k,i in enumerate(free)}; L=len(free)
    ff=[]
    for i in free:
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j in free_set and i<j:
                ff.append((i,j))
    M=len(ff)
    need=[2]*L
    for i in free:
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j is None or j in free_set: continue
            op=NEIGHBOR[d][2]
            if op in CONNECTS[pos[j][2]]: need[floc[i]]-=1
    fadj=collections.defaultdict(list)
    for ei,(a,b) in enumerate(ff):
        fadj[floc[a]].append((floc[b],ei)); fadj[floc[b]].append((floc[a],ei))
    forced=[]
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
            if on: forced.append((i,j))
    total_ff=N-len(forced)
    # propagate on a copy of `dec` (dict edge->bool for decided free-free edges). Returns full dec or None.
    def propagate(dec):
        # build union-find over forced + decided-true free-free edges
        parent=list(range(N)); size=[1]*N; ce=[0]*N
        def find(x):
            r=x
            while parent[r]!=r: r=parent[r]
            return r
        def add(a,b):
            ra,rb=find(a),find(b)
            if ra==rb:
                ce[ra]+=1
                if ce[ra]>size[ra]: return False
                return True
            if size[ra]<size[rb]: ra,rb=rb,ra
            parent[rb]=ra; size[ra]+=size[rb]; ce[ra]+=ce[rb]+1
            return True
        for a,b in forced:
            if not add(a,b): return None
        # degf for free vertices
        degf=[0]*L
        for ei,(a,b) in enumerate(ff):
            if dec.get(ei,True if False else None):
                pass
        # iterate propagation
        # active undecided edges per free vertex
        undecided=set(ei for ei in range(M) if ei not in dec)
        # we need to propagate degree-2 forcing
        # maintain for each free vertex the count of decided-on and undecided
        # Start by processing vertices that are forced
        q=collections.deque()
        for i in range(L):
            q.append(i)
        # We'll recompute on the fly. Use mutable local dec and active tracking.
        decided_on=[False]*M
        active=[True]*M
        for ei in range(M):
            if ei in dec:
                active[ei]=False
                if dec[ei]: decided_on[ei]=True; a,b=ff[ei]; degf[floc[a]]+=1; degf[floc[b]]+=1
        changed=True
        # worklist of vertices
        wl=collections.deque(range(L))
        while wl:
            i=wl.popleft()
            oc=degf[i]; ac=sum(1 for (j,ei) in fadj[i] if active[ei])
            rem=need[i]-oc
            if rem<0 or rem>ac: return None
            if rem==0:
                for (j,ei) in fadj[i]:
                    if active[ei]:
                        active[ei]=False; dec[ei]=False; wl.append(j)
            elif rem==ac and ac>0:
                for (j,ei) in fadj[i]:
                    if active[ei]:
                        a,b=ff[ei]
                        if not add(a,b): return None
                        active[ei]=False; dec[ei]=True; degf[i]+=1; degf[j]+=1; wl.append(j)
        # check all decided
        for ei in range(M):
            if active[ei]:
                return 'INCOMPLETE'
        # all decided: check single cycle
        roots=set(find(i) for i in range(N))
        oncount=len(forced)+sum(1 for ei in range(M) if dec[ei])
        if len(roots)==1 and oncount==N:
            return dec
        return None  # not a valid single cycle
    result=[None]; nodes=[0]; t0=time.time()
    dec={}
    def search(dec):
        if result[0] is not None: return
        if time.time()-t0>time_limit: result[0]='TIMEOUT'; return
        nodes[0]+=1
        res=propagate(dict(dec))
        if res is None: return
        if res=='INCOMPLETE':
            # branch on an undecided edge
            # find edge still active: re-derive which are undecided after propagation
            # propagate mutated the copy res? No—propagate returns None/'INCOMPLETE' without the copy.
            # We need the propagated dec. Let me re-run propagate returning the partial.
            return
        if isinstance(res,dict):
            result[0]=res
            return
    # Need propagate to return the partial dec on INCOMPLETE. Rewrite search to use a propagate that returns (status, dec).
    result=[None]; nodes=[0]; t0=time.time()
    def search2(dec):
        if result[0] is not None: return
        if time.time()-t0>time_limit: result[0]='TIMEOUT'; return
        nodes[0]+=1
        parent=list(range(N)); size=[1]*N; ce=[0]*N
        def find(x):
            r=x
            while parent[r]!=r: r=parent[r]
            return r
        def add(a,b):
            ra,rb=find(a),find(b)
            if ra==rb:
                ce[ra]+=1
                if ce[ra]>size[ra]: return False
                return True
            if size[ra]<size[rb]: ra,rb=rb,ra
            parent[rb]=ra; size[ra]+=size[rb]; ce[ra]+=ce[rb]+1
            return True
        for a,b in forced:
            if not add(a,b): return
        degf=[0]*L; active=[True]*M; d=dict(dec)
        for ei in range(M):
            if ei in dec:
                active[ei]=False
                if dec[ei]: a,b=ff[ei]; degf[floc[a]]+=1; degf[floc[b]]+=1
        wl=collections.deque(range(L)); ok=True
        while wl:
            i=wl.popleft()
            oc=degf[i]; ac=sum(1 for (j,ei) in fadj[i] if active[ei]); rem=need[i]-oc
            if rem<0 or rem>ac: ok=False; break
            if rem==0:
                for (j,ei) in fadj[i]:
                    if active[ei]: active[ei]=False; d[ei]=False; wl.append(j)
            elif rem==ac and ac>0:
                for (j,ei) in fadj[i]:
                    if active[ei]:
                        a,b=ff[ei]
                        if not add(a,b): ok=False; break
                        active[ei]=False; d[ei]=True; degf[i]+=1; degf[j]+=1; wl.append(j)
                if not ok: break
        if not ok: return
        # find undecided
        be=None
        for ei in range(M):
            if active[ei]:
                be=ei; break
        if be is None:
            roots=set(find(i) for i in range(N))
            oncount=len(forced)+sum(1 for ei in range(M) if d[ei])
            if len(roots)==1 and oncount==N:
                result[0]=d
            return
        a,b=ff[be]; fa,fb=floc[a],floc[b]
        # branch OFF
        search2(d | {be:False})
        if result[0] is not None: return
        # branch ON
        search2(d | {be:True})
    search2({})
    return result[0], nodes[0]

for name,f,exp in [('ex1','days/day09/solution-FH-Qwen3_8_27b_default/_ex1.txt',662985),('ex3','days/day09/solution-FH-Qwen3_8_27b_default/_ex3.txt',2663193)]:
    t0=time.time()
    res,nodes=solve_global(open(f).read(),time_limit=60)
    print(name,'nodes',nodes,'time',round(time.time()-t0,3),'result','FOUND' if res else 'none')
