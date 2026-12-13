import sys, collections, time
sys.setrecursionlimit(200000)
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)
exec(open('days/day09/solution-FH-Qwen3_8_27b_default/_bm.py').read().split('for name,f in')[0])

def solve(data, time_limit=None):
    grid,rows,cols,vid,pos,N,ports,free,free_set,need,ff=build(data)
    M=len(ff)
    # vertex degree contribution from FORCED fixed edges (fixed-fixed + fixed-free forced on)
    base_deg=[0]*N
    for i in range(N):
        sh=pos[i][2]
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j is None or i>j: continue
            # this undirected edge (i,j): is it forced ON?
            # forced on if BOTH endpoints' fixed shapes include the connecting direction
            if i in free_set and j in free_set:
                continue  # variable
            # at least one fixed. Edge on iff the fixed endpoint(s) connect toward the other.
            # A fixed-free edge is forced on iff the fixed shape connects toward free (free shape adapts).
            on=False
            if i in free_set:
                # j fixed: edge on iff j connects toward i (direction from j to i = opposite of d from i)
                op=NEIGHBOR[d][2]
                on = op in CONNECTS[pos[j][2]]
            elif j in free_set:
                op=NEIGHBOR[d][2]
                on = op in CONNECTS[pos[i][2]]
            else:
                # both fixed: both must agree
                op=NEIGHBOR[d][2]
                on_i = op in CONNECTS[pos[i][2]]
                # j to i direction is opposite of d (from j it's NEIGHBOR[d][2]); check j connects toward i
                op_j = NEIGHBOR[d][2]  # from i's perspective d; from j it's opposite = NEIGHBOR[d][2]
                # j's direction toward i:
                dir_j_to_i = NEIGHBOR[d][2]
                on_j = dir_j_to_i in CONNECTS[pos[j][2]]
                on = on_i and on_j
            if on:
                base_deg[i]+=1; base_deg[j]+=1
    # free-free edges are variables. need[i] for free i = required degree from free-free edges
    # (lneed already = 2 - base_deg among free neighbors; but we stored need from build using fixed neighbors only)
    lneed=[2-base_deg[i] for i in free]  # required on-edges among free neighbors
    floc={i:k for k,i in enumerate(free)}; L=len(free)
    fadj=collections.defaultdict(list)
    for ei,(a,b) in enumerate(ff):
        fadj[floc[a]].append((floc[b],ei));fadj[floc[b]].append((floc[a],ei))
    # state
    deg=[0]*L  # current on-degree among free-free edges
    on=[False]*M; active=[True]*M
    # union-find over N trace vertices for ON free-free edges + we consider fixed backbone separately
    # For cycle detection: union ON edges. Fixed backbone: we need to union fixed ON edges too.
    # Build DSU with rollback over N.
    parent=list(range(N)); size=[1]*N
    hist=[]
    def find(x):
        r=x
        while parent[r]!=r: r=parent[r]
        return r
    def union(a,b):
        ra,rb=find(a),find(b)
        if ra==rb: return 'cycle'
        if size[ra]<size[rb]: ra,rb=rb,ra
        parent[rb]=ra; size[ra]+=size[rb]; hist.append((rb,ra,size[ra]))
        return ra
    # union fixed ON edges (backbone)
    for i in range(N):
        sh=pos[i][2]
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j is None or i>j: continue
            if i in free_set and j in free_set: continue
            op=NEIGHBOR[d][2]
            on=False
            if i in free_set: on= op in CONNECTS[pos[j][2]]
            elif j in free_set:
                dir_j_to_i=NEIGHBOR[d][2]; on= dir_j_to_i in CONNECTS[pos[i][2]]
            else:
                op=NEIGHBOR[d][2]; on_i=op in CONNECTS[pos[i][2]]
                on_j= NEIGHBOR[d][2] in CONNECTS[pos[j][2]]
                on=on_i and on_j
            if on: union(i,j)
    # propagate with worklist; rollback stack
    rb=[]  # rollback records
    def record():
        rb.append(0)  # placeholder
    def rollback_to(marker):
        while len(rb)>marker:
            rb.pop()
        # we need to undo; let's track changes in a structured way instead
    # Simpler: keep explicit snapshots via lists
    return

# The above is getting complicated. Let me restructure with explicit state and recursion + rollback.
print("stub")
