import sys, collections, time
sys.setrecursionlimit(300000)
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)
exec(open('days/day09/solution-FH-Qwen3_8_27b_default/_bm.py').read().split('for name,f in')[0])

def solve(data, time_limit=None):
    start=time.time()
    grid,rows,cols,vid,pos,N,ports,free,free_set,need,ff=build(data)
    M=len(ff)
    floc={i:k for k,i in enumerate(free)}; L=len(free)
    fadj=collections.defaultdict(list)
    for ei,(a,b) in enumerate(ff):
        fadj[floc[a]].append((floc[b],ei)); fadj[floc[b]].append((floc[a],ei))
    lneed=[need[i] for i in free]
    # forced on-edges: at least one fixed endpoint and on
    forced_edges=[]
    for i in range(N):
        for di in range(4):
            j=ports[i][di]
            if j is None or i>j: continue
            if i in free_set and j in free_set: continue
            on=False
            if i in free_set:
                on= NEIGHBOR[DIRS[di]][2] in CONNECTS[pos[j][2]]
            elif j in free_set:
                on= NEIGHBOR[DIRS[di]][2] in CONNECTS[pos[i][2]]
            else:
                on= (NEIGHBOR[DIRS[di]][2] in CONNECTS[pos[i][2]]) and (NEIGHBOR[DIRS[di]][2] in CONNECTS[pos[j][2]])
            if on: forced_edges.append((i,j))
    parent=list(range(N)); size=[1]*N; ce=[0]*N; hist=[]
    def find(x):
        r=x
        while parent[r]!=r: r=parent[r]
        return r
    def union(a,b):
        ra,rb=find(a),find(b)
        if ra==rb:
            before=ce[ra]; ce[ra]+=1; hist.append(('s',ra,before))
            return ce[ra]<=size[ra]
        if size[ra]<size[rb]: ra,rb=rb,ra
        bs=size[ra]; bce=ce[ra]; brs=size[rb]
        parent[rb]=ra; size[ra]+=size[rb]; ce[ra]+=ce[rb]+1
        hist.append(('m',rb,ra,bs,bce,brs))
        return ce[ra]<=size[ra]
    def rollback_to(m):
        while len(hist)>m:
            rec=hist.pop()
            if rec[0]=='s': ce[rec[1]]=rec[2]
            else:
                _,rb,ra,bs,bce,brs=rec
                parent[rb]=rb; size[ra]=bs; ce[ra]=bce; size[rb]=brs
    for a,b in forced_edges:
        if not union(a,b): return None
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
                    if active[ei]: active[ei]=False; on[ei]=False; q.append(j)
            elif rem==ac and ac>0:
                for (j,ei) in fadj[i]:
                    if active[ei]:
                        active[ei]=False; on[ei]=True; degf[i]+=1; degf[j]+=1
                        if not union(free[i],free[j]): return False
                        q.append(j)
        return True
    result=[None]; nodes=[0]
    def search():
        if time.time()-start>time_limit: result[0]='TIMEOUT'; return
        nodes[0]+=1
        if not propagate(): return
        be=None
        for ei in range(M):
            if active[ei]: be=ei; break
        if be is None:
            roots=set(find(i) for i in range(N))
            oncount=len(forced_edges)+sum(1 for ei in range(M) if on[ei])
            if len(roots)==1 and oncount==N:
                result[0]=on[:]
            return
        a,b=ff[be]; fa,fb=floc[a],floc[b]
        m=len(hist)
        # try both
        for val in (False,True):
            on[be]=val; active[be]=False
            if val: degf[fa]+=1; degf[fb]+=1
            if val:
                if not union(a,b):
                    active[be]=True; degf[fa]-=1; degf[fb]-=1; rollback_to(m); continue
            q.extend([fa,fb])
            ok=propagate()
            if ok: search()
            if result[0] is not None: rollback_to(m); active[be]=True; return
            active[be]=True; rollback_to(m)
        return
    for i in range(L): q.append(i)
    search()
    return result[0], nodes[0]

if __name__=='__main__':
    for name,f,exp in [('ex1','days/day09/solution-FH-Qwen3_8_27b_default/_ex1.txt',662985),('ex3','days/day09/solution-FH-Qwen3_8_27b_default/_ex3.txt',2663193)]:
        t0=time.time()
        res,nodes=solve(open(f).read(), time_limit=30)
        print(name,'nodes',nodes,'time',round(time.time()-t0,4),'result',res)
