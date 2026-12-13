import sys, collections, time
sys.setrecursionlimit(200000)
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)
exec(open('days/day09/solution-FH-Qwen3_8_27b_default/_bm.py').read().split('for name,f in')[0])

def solve(data, time_limit=None, start=None):
    start=time.time()
    grid,rows,cols,vid,pos,N,ports,free,free_set,need,ff=build(data)
    M=len(ff)
    floc={i:k for k,i in enumerate(free)}; L=len(free)
    fadj=collections.defaultdict(list)
    for ei,(a,b) in enumerate(ff):
        fadj[floc[a]].append((floc[b],ei));fadj[floc[b]].append((floc[a],ei))
    lneed=[need[i] for i in free]
    base_deg=[0]*N; forced_edges=[]
    for i in range(N):
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j is None or i>j: continue
            if i in free_set and j in free_set: continue
            on=False
            if i in free_set: on= NEIGHBOR[d][2] in CONNECTS[pos[j][2]]
            elif j in free_set: on= NEIGHBOR[d][2] in CONNECTS[pos[i][2]]
            else: on= (NEIGHBOR[d][2] in CONNECTS[pos[i][2]]) and (NEIGHBOR[d][2] in CONNECTS[pos[j][2]])
            if on:
                base_deg[i]+=1; base_deg[j]+=1; forced_edges.append((i,j))
    parent=list(range(N)); size=[1]*N; comp_edges=[0]*N; hist=[]
    def find(x):
        r=x
        while parent[r]!=r: r=parent[r]
        return r
    def union(a,b):
        ra,rb=find(a),find(b)
        if ra==rb:
            comp_edges[ra]+=1; hist.append(('self',ra))
            return comp_edges[ra]<=size[ra]
        if size[ra]<size[rb]: ra,rb=rb,ra
        parent[rb]=ra; size[ra]+=size[rb]; comp_edges[ra]+=comp_edges[rb]+1
        hist.append(('merge',rb,ra,size[rb],comp_edges[rb]-1+ (comp_edges[ra]-comp_edges[rb])-1) )
        # recompute: store before-merge sizes
        return comp_edges[ra]<=size[ra]
    # fix union rollback properly
    hist=[]
    def union2(a,b):
        ra,rb=find(a),find(b)
        if ra==rb:
            before=comp_edges[ra]; comp_edges[ra]+=1; hist.append(('self',ra,before))
            return comp_edges[ra]<=size[ra]
        if size[ra]<size[rb]: ra,rb=rb,ra
        before_s=size[ra]; before_ce=comp_edges[ra]; before_rb_s=size[rb]
        parent[rb]=ra; size[ra]+=size[rb]; comp_edges[ra]+=comp_edges[rb]+1
        hist.append(('merge',rb,ra,before_s,before_ce,before_rb_s))
        return comp_edges[ra]<=size[ra]
    def rollback_to(marker):
        while len(hist)>marker:
            rec=hist.pop()
            if rec[0]=='self':
                ra=rec[1]; comp_edges[ra]=rec[2]
            else:
                _,rb,ra,bs,bce,brs=rec
                parent[rb]=rb; size[ra]=bs; comp_edges[ra]=bce; size[rb]=brs
    for (a,b) in forced_edges:
        if not union2(a,b): return None
    on=[False]*M; active=[True]*M; degf=[0]*L
    q=collections.deque()
    def propagate():
        while q:
            i=q.popleft()
            oc=degf[i]; ac=sum(1 for (j,ei) in fadj[i] if active[ei])
            rem=lneed[i]-oc
            if rem<0 or rem>ac: return False
            if rem==0:
                for (j,ei) in fadj[i]:
                    if active[ei]:
                        active[ei]=False; on[ei]=False; q.append(j)
            elif rem==ac and ac>0:
                for (j,ei) in fadj[i]:
                    if active[ei]:
                        active[ei]=False; on[ei]=True; degf[i]+=1; degf[j]+=1
                        if not union2(free[i],free[j]): return False
                        q.append(j)
        return True
    found=[None]; nodes=[0]
    def search():
        if time.time()-start>time_limit: 
            found[0]='TIMEOUT'; return
        nodes[0]+=1
        if propagate():
            pass
        else:
            return
        # find undetermined edge
        be=None
        for ei in range(M):
            if active[ei]: be=ei; break
        if be is None:
            # all decided: check single cycle
            roots=set(find(i) for i in range(N))
            oncount=len(forced_edges)+sum(1 for ei in range(M) if on[ei])
            if len(roots)==1 and oncount==N:
                found[0]=on
            return
        a,b=ff[be]; fa,fb=floc[a],floc[b]
        # try OFF first then ON (or use heuristic)
        # snapshot
        m=len(hist)
        for val in (False, True):
            on[be]=val; active[be]=False
            if val:
                degf[fa]+=1; degf[fb]+=1
                # union
                if not union2(a,b):
                    active[be]=True; degf[fa]-=1; degf[fb]-=1; rollback_to(m)
                    continue
                # propagate
                q.extend([fa,fb])
                ok=propagate()
                if ok:
                    search()
                    if found[0] is not None: 
                        rollback_to(m); return
            else:
                q.extend([fa,fb])
                ok=propagate()
                if ok:
                    search()
                    if found[0] is not None:
                        active[be]=True; rollback_to(m); return
            active[be]=True; rollback_to(m)
            if found[0] is not None: return
    for i in range(L): q.append(i)
    search()
    return found[0], nodes[0]

if __name__=='__main__':
    for name,f,exp in [('ex1','days/day09/solution-FH-Qwen3_8_27b_default/_ex1.txt',662985),('ex3','days/day09/solution-FH-Qwen3_8_27b_default/_ex3.txt',2663193)]:
        t0=time.time()
        res,nodes=solve(open(f).read(), time_limit=30)
        print(name,'nodes',nodes,'time',time.time()-t0,'result',res)
