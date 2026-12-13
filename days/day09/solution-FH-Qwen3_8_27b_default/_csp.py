import sys, collections, time
sys.setrecursionlimit(100000)
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)
exec(open('days/day09/solution-FH-Qwen3_8_27b_default/_bm.py').read().split('for name,f in')[0])

def solve_full(data, time_limit=None):
    grid,rows,cols,vid,pos,N,ports,free,free_set,need,ff=build(data)
    M=len(ff)
    # map free vid -> local index
    floc={i:k for k,i in enumerate(free)}
    L=len(free)
    # adjacency: free-local index -> list of (other local idx, edge global idx)
    fadj=collections.defaultdict(list)
    for ei,(a,b) in enumerate(ff):
        fa,fb=floc[a],floc[b]
        fadj[fa].append((fb,ei));fadj[fb].append((fa,ei))
    # need in local
    lneed=[need[i] for i in free]
    # current on/degree state
    deg=[0]*L
    on=[False]*M
    remain=[len(fadj[i]) for i in range(L)]  # remaining active edges
    active=[True]*M
    # DSU over all N trace vertices for single-cycle; init: each fixed vertex already has 2 forced edges? 
    # We'll build DSU incrementally as we decide edges.
    # For fixed-fixed and fixed-free edges that are forced by shape, add them.
    # Compute forced edges (fixed-fixed and fixed-free from fixed shapes)
    parent=list(range(N)); size=[1]*N
    def find(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]; x=parent[x]
        return x
    # We'll union as we add edges; but fixed-fixed forced edges exist.
    # Simpler: at search time, build DSU fresh from all decided edges at leaves only? 
    # For pruning we need incremental. Let's maintain DSU with rollback.
    # We add edges (forced + decided) to DSU.
    hist=[]
    def union(a,b):
        ra,rb=find(a),find(b)
        if ra==rb: return False  # cycle
        if size[ra]<size[rb]: ra,rb=rb,ra
        parent[rb]=ra; size[ra]+=size[rb]
        hist.append((rb,ra,size[ra]))
        return True
    def rollback(n):
        for _ in range(n):
            rb,ra,oldsz=hist.pop()
            parent[rb]=rb; size[ra]=oldsz
    # Add fixed edges first (all non-free-free forced-on edges)
    fixed_edges=[]  # (a,b) trace-vid pairs forced on
    # fixed-fixed: both fixed, edge on if shape connects
    seen=set()
    for i in range(N):
        sh=pos[i][2]
        if sh=='#': continue
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j is None: continue
            if i>j: continue
            op=NEIGHBOR[d][2]
            on_edge = op in CONNECTS[sh] if sh!='.' else None
            # if either endpoint free, it's a free-free or fixed-free; only fixed-fixed forced here
            if i not in free_set and j not in free_set:
                if on_edge:
                    fixed_edges.append((i,j))
    for (a,b) in fixed_edges:
        union(a,b)
    # Now free-free edges are variables.
    # Propagation queue
    q=collections.deque()
    # initial: vertices where deg+? force. A vertex v forces remaining active edges if need[local]==0 (all off) or ==remain (all on)
    # need here is the number of free-free edges that must be ON.
    # Let's define for local vertex i: must_on = lneed[i]; cur_on=deg[i]; active edges count=remain[i]
    # force all-off if must_on - cur_on == 0 ; force all-on if must_on-cur_on == remain[i]
    # but deg here counts free-free on-edges only.
    def force(i, val):
        # set all active edges of i to val (only those still active)
        changed=False
        for (j,ei) in fadj[i]:
            if active[ei]:
                active[ei]=False
                on[ei]=val
                if val:
                    deg[i]+=1;deg[j]+=1
                remain[i]-=1;remain[j]-=1
                changed=True
                # enqueue j
                q.append(j)
        return changed
    # We need to handle that forcing i also affects j's counts; just enqueue j.
    # Let's recompute on the fly.
    # Main propagate loop
    def propagate():
        # recompute: for each vertex, compute cur_on (deg) and active count
        # Use a worklist
        processed=False
        while q:
            i=q.popleft()
            # count active and cur on among active
            ac=sum(1 for (j,ei) in fadj[i] if active[ei])
            oc=sum(1 for (j,ei) in fadj[i] if not active[ei] and on[ei])
            must=lneed[i]
            rem=must-oc
            if rem<0 or rem>ac:
                return False
            if ac==0:
                if oc!=must: return False
                continue
            if rem==0:
                if force(i, False): processed=True
            elif rem==ac:
                if force(i, True): processed=True
        return True
    # init queue: all local vertices
    for i in range(L): q.append(i)
    if not propagate():
        return None,'propagate fail'
    # count undetermined
    und=0
    for ei in range(M):
        if active[ei]: und+=1
    return und, on, active, fadj, lneed, remain, ff, free, floc, fixed_edges, parent, size, deg

if __name__=='__main__':
    data=open('inputs/day09/puzzle_input.txt').read()
    res=solve_full(data)
    if isinstance(res,tuple) and res[0] is None:
        print('FAIL',res[1])
    else:
        und=res[0]
        print('undetermined edges after propagation:',und)
