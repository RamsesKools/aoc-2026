import sys, collections, time
sys.setrecursionlimit(1000000)
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)

def solve_global(data, time_limit=30):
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
    ff=[]; fff={}
    for i in free:
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j in free_set and i<j:
                ei=len(ff); ff.append((i,j)); fff[(i,j)]=ei
    M=len(ff)
    # need per free vertex
    need=[2]*L
    for i in free:
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j is None or j in free_set: continue
            op=NEIGHBOR[d][2]
            if op in CONNECTS[pos[j][2]]: need[floc[i]]-=1
    # adjacency in free space
    fadj=collections.defaultdict(list)
    for ei,(a,b) in enumerate(ff):
        fadj[floc[a]].append((floc[b],ei)); fadj[floc[b]].append((floc[a],ei))
    # forced on-edges (fixed-fixed, fixed-free)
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
    # total free-free on-edges needed
    total_ff = N - len(forced)
    # union-find with rollback over N
    parent=list(range(N)); size=[1]*N; comp_edges=[0]*N  # edges in component
    hist=[]
    def find(x):
        r=x
        while parent[r]!=r: r=parent[r]
        return r
    def add_edge(a,b):
        ra,rb=find(a),find(b)
        if ra==rb:
            before=comp_edges[ra]
            comp_edges[ra]+=1; hist.append(('self',ra,before))
            if comp_edges[ra] > size[ra]:
                return False  # premature/multiple cycle
            return True  # ok only if it's the single cycle (we check edges==N globally)
        if size[ra]<size[rb]: ra,rb=rb,ra
        bs=size[ra]; bce=comp_edges[ra]; brs=size[rb]; bce2=comp_edges[rb]
        parent[rb]=ra; size[ra]+=size[rb]; comp_edges[ra]+=comp_edges[rb]+1
        hist.append(('merge',rb,ra,bs,bce,brs,bce2))
        return True
    def rollback_to(m):
        while len(hist)>m:
            rec=hist.pop()
            if rec[0]=='self':
                comp_edges[rec[1]]=rec[2]
            else:
                _,rb,ra,bs,bce,brs,bce2=rec
                parent[rb]=rb; size[ra]=bs; comp_edges[ra]=bce; size[rb]=brs
    # add forced edges
    for a,b in forced:
        if not add_edge(a,b):
            return None
    # degree state for free vertices
    degf=[0]*L
    on=[None]*M  # free-free edge decision
    # propagation queue
    def propagate(q):
        while q:
            i=q.popleft()
            oc=degf[i]; ac=sum(1 for (j,ei) in fadj[i] if on[ei] is None)
            rem=need[i]-oc
            if rem<0 or rem>ac: return False
            if rem==0:
                for (j,ei) in fadj[i]:
                    if on[ei] is None:
                        on[ei]=False
                        q.append(j)
            elif rem==ac and ac>0:
                for (j,ei) in fadj[i]:
                    if on[ei] is None:
                        a,b=ff[ei]; add_edge(a,b); on[ei]=True; degf[floc[a]]+=1; degf[floc[b]]+=1
                        q.append(j)
        return True
    result=[None]; nodes=[0]; t0=time.time()
    def search():
        if result[0] is not None: return
        if time.time()-t0>time_limit: result[0]='TIMEOUT'; return
        nodes[0]+=1
        q=collections.deque(range(L))
        if not propagate(q): return
        # check done
        done=all(on[ei] is not None for ei in range(M))
        if done:
            roots=set(find(i) for i in range(N))
            oncount=len(forced)+sum(1 for ei in range(M) if on[ei])
            if len(roots)==1 and oncount==N:
                result[0]=on[:]
            return
        # branch: pick free-free edge, MRV by vertex
        be=None; best=None
        for ei in range(M):
            if on[ei] is None:
                a,b=ff[ei]; fa,fb=floc[a],floc[b]
                av=sum(1 for (j,e2) in fadj[fa] if on[e2] is None)
                bv=sum(1 for (j,e2) in fadj[fb] if on[e2] is None)
                key=min(av,bv)
                if best is None or key<best[0]:
                    best=(key,ei); be=ei
        if be is None:
            return
        a,b=ff[be]; fa,fb=floc[a],floc[b]
        m=len(hist)
        # try OFF
        on[be]=False
        q=collections.deque([fa,fb])
        ok=propagate(q)
        if ok: search()
        # try ON
        on[be]=None
        m2=len(hist)
        on[be]=True
        ok2=add_edge(a,b)
        if ok2:
            degf[fa]+=1; degf[fb]+=1
            q=collections.deque([fa,fb])
            if propagate(q): search()
            degf[fa]-=1; degf[fb]-=1
            rollback_to(m2)
        on[be]=None
        rollback_to(m)
    search()
    return result[0], nodes[0]

for name,f,exp in [('ex1','days/day09/solution-FH-Qwen3_8_27b_default/_ex1.txt',662985),('ex3','days/day09/solution-FH-Qwen3_8_27b_default/_ex3.txt',2663193)]:
    t0=time.time()
    res,nodes=solve_global(open(f).read(),time_limit=30)
    print(name,'nodes',nodes,'time',round(time.time()-t0,3),'result',(res if res=='TIMEOUT' else 'FOUND' if res is not None else 'none'))
