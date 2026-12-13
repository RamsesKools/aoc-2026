import sys, collections, time
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)
exec(open('days/day09/solution-FH-Qwen3_8_27b_default/_bm.py').read().split('for name,f in')[0])

def solve_clean(members, need, ff, cap=2):
    mset=set(members)
    loc=[(a,b) for (a,b) in ff if a in mset and b in mset]
    M=len(loc)
    adj=collections.defaultdict(list)
    for ei,(a,b) in enumerate(loc):
        adj[a].append((b,ei));adj[b].append((a,ei))
    degreq={i:need[i] for i in members}
    avail={i:len(adj[i]) for i in members}
    for i in members:
        if degreq[i]<0 or degreq[i]>avail[i]: return 0
    on=[False]*M
    cnt=[0]
    # degrees
    deg={i:0 for i in members}
    # count remaining available edges incident to each vertex
    remain={i:avail[i] for i in members}
    active=[True]*M
    def rec():
        if cnt[0]>=cap: return
        # check feasibility & find forced/branch
        # pick vertex v with smallest remain (MRV); if remain==degreq -> force all on; if remain==0 must have deg==degreq
        # We'll find an active edge to branch, but first prune.
        # Find a vertex that is forced
        best_v=None;best_mrv=None
        for i in members:
            if cnt[0]>=cap: return
            # feasibility
            if deg[i]>degreq[i]: return  # over
            if deg[i]+remain[i]<degreq[i]: return  # can't reach
        # choose branch edge: among active edges, pick incident to vertex with smallest remain
        # find active edge
        be=None
        for i in members:
            if remain[i]<0: return
            # MRV heuristic: pick active edge at vertex with minimal remain+deg gap
            for (j,ei) in adj[i]:
                if active[ei]:
                    if be is None or (degreq[i]-deg[i])<0:
                        be=ei
            # we want a deterministic branch; just pick first active edge
            for (j,ei) in adj[i]:
                if active[ei]:
                    be=ei; break
            if be is not None: break
        if be is None:
            # no active edges -> check all deg==degreq
            for i in members:
                if deg[i]!=degreq[i]: return
            cnt[0]+=1
            return
        # try on
        a,b=loc[be]
        save=on[be]
        on[be]=True; active[be]=False
        deg[a]+=1;deg[b]+=1;remain[a]-=1;remain[b]-=1
        ok=True
        if deg[a]>degreq[a] or deg[b]>degreq[b]: ok=False
        if ok:
            rec()
        deg[a]-=1;deg[b]-=1;remain[a]+=1;remain[b]+=1;active[be]=True;on[be]=save
        if cnt[0]>=cap: return
        # try off
        on[be]=False; active[be]=False
        remain[a]-=1;remain[b]-=1
        ok=True
        # feasibility: can a,b still reach degreq?
        if deg[a]+remain[a]<degreq[a] or deg[b]+remain[b]<degreq[b]: ok=False
        if ok:
            rec()
        remain[a]+=1;remain[b]+=1;active[be]=True;on[be]=save
    rec()
    return cnt[0]

# test ex1
for name,f in [('ex1','days/day09/solution-FH-Qwen3_8_27b_default/_ex1.txt'),('ex3','days/day09/solution-FH-Qwen3_8_27b_default/_ex3.txt')]:
    grid,rows,cols,vid,pos,N,ports,free,free_set,need,ff=build(open(f).read())
    adj=collections.defaultdict(set)
    for a,b in ff: adj[a].add(b);adj[b].add(a)
    seen=set();comps=[]
    for i in free:
        if i in seen: continue
        st=[i];seen.add(i);c=[]
        while st:
            x=st.pop();c.append(x)
            for y in adj[x]:
                if y not in seen: seen.add(y);st.append(y)
            comps.append(c)
    dist=collections.Counter()
    for c in comps:
        n=solve_clean(c,need,ff,cap=3);dist[n]+=1
    print(name,dict(sorted(dist.items())))
