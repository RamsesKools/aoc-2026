import sys, collections, time
sys.setrecursionlimit(200000)
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)
exec(open('days/day09/solution-FH-Qwen3_8_27b_default/_bm.py').read().split('for name,f in')[0])

def solve(data):
    grid,rows,cols,vid,pos,N,ports,free,free_set,need,ff=build(data)
    M=len(ff)
    floc={i:k for k,i in enumerate(free)}; L=len(free)
    fadj=collections.defaultdict(list)
    for ei,(a,b) in enumerate(ff):
        fadj[floc[a]].append((floc[b],ei));fadj[floc[b]].append((floc[a],ei))
    lneed=[need[i] for i in free]
    # base degree from forced (fixed-fixed / fixed-free) edges
    base_deg=[0]*N
    forced_edges=[]
    for i in range(N):
        sh=pos[i][2]
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j is None or i>j: continue
            if i in free_set and j in free_set: continue
            on=False
            if i in free_set:
                on= NEIGHBOR[d][2] in CONNECTS[pos[j][2]]
            elif j in free_set:
                on= NEIGHBOR[d][2] in CONNECTS[pos[i][2]]
            else:
                on= (NEIGHBOR[d][2] in CONNECTS[pos[i][2]]) and (NEIGHBOR[d][2] in CONNECTS[pos[j][2]])
            if on:
                base_deg[i]+=1; base_deg[j]+=1; forced_edges.append((i,j))
    for i in free:
        if lneed[floc[i]]<0 or lneed[floc[i]]>len(fadj[floc[i]]):
            return None
    # UnionFind with rollback over N vertices, plus per-component edge counts
    parent=list(range(N)); size=[1]*N; comp_edges=[0]*N  # number of ON edges in component root
    hist=[]
    def find(x):
        r=x
        while parent[r]!=r: r=parent[r]
        return r
    def union(a,b):
        ra,rb=find(a),find(b)
        if ra==rb:
            # adding edge within component
            comp_edges[ra]+=1
            hist.append(('self',ra))
            if comp_edges[ra] > size[ra]:
                return False  # too many edges -> multiple cycles
            return True
        if size[ra]<size[rb]: ra,rb=rb,ra
        parent[rb]=ra; size[ra]+=size[rb]; comp_edges[ra]+=comp_edges[rb]+1
        hist.append(('merge',rb,ra,size[rb],comp_edges[rb]))
        if comp_edges[ra] > size[ra]:
            return False
        return True
    def rollback(n):
        for _ in range(n):
            rec=hist.pop()
            if rec[0]=='self':
                ra=rec[1]; comp_edges[ra]-=1
            else:
                _,rb,ra,sz,ce=rec
                parent[rb]=rb; size[ra]-=sz; comp_edges[ra]-=ce
    # init: add forced edges
    for (a,b) in forced_edges:
        if not union(a,b):
            return None  # contradiction in fixed backbone
    # state for free vars
    on=[False]*M; active=[True]*M
    degf=[0]*L  # on-degree among free-free
    q=collections.deque()
    # propagate
    def propagate():
        while q:
            i=q.popleft()
            oc=degf[i]
            ac=sum(1 for (j,ei) in fadj[i] if active[ei])
            rem=lneed[i]-oc
            if rem<0 or rem>ac:
                return False
            if rem==0:
                for (j,ei) in fadj[i]:
                    if active[ei]:
                        active[ei]=False; on[ei]=False
                        q.append(j)
            elif rem==ac and ac>0:
                for (j,ei) in fadj[i]:
                    if active[ei]:
                        active[ei]=False; on[ei]=True
                        degf[i]+=1; degf[j]+=1
                        # union the two free vertices
                        if not union(free[i], free[j]):
                            return False
                        q.append(j)
        return True
    for i in range(L): q.append(i)
    if not propagate():
        return None
    # count undetermined
    und=[ei for ei in range(M) if active[ei]]
    if not und:
        # all determined -> check single cycle
        # build DSU fresh: forced + on free-free
        p=list(range(N)); sz=[1]*N
        def f(x):
            while p[x]!=x: p[x]=p[p[x]];x=p[x]
            return x
        for (a,b) in forced_edges: union_f(a,b)
        roots=set(f(i) for i in range(N))
        # count ON edges total = N
        oncount=len(forced_edges)+sum(1 for ei in range(M) if on[ei])
        return roots, oncount
    return ('undetermined', und, on, active, degf, q, L, ff, fadj, floc, free, forced_edges)

def union_f(a,b,p,sz):
    ra,rb= a,b
    def find(x):
        while p[x]!=x: p[x]=p[p[x]];x=p[x]
        return x
    ra,rb=find(a),find(b)
    if ra!=rb:
        p[rb]=ra

if __name__=='__main__':
    for name,f in [('ex1','days/day09/solution-FH-Qwen3_8_27b_default/_ex1.txt'),('ex3','days/day09/solution-FH-Qwen3_8_27b_default/_ex3.txt')]:
        t0=time.time()
        res=solve(open(f).read())
        print(name, 'time', time.time()-t0, res if isinstance(res,tuple) and res and res[0]!='undetermined' else (res[0] if isinstance(res,tuple) else res))
