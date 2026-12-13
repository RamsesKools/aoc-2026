import sys, collections, time
sys.setrecursionlimit(1000000)
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)
# Reuse build from _dbg16
exec(open('days/day09/solution-FH-Qwen3_8_27b_default/_dbg16.py').read().split('data=open')[0])
data=open('days/day09/solution-FH-Qwen3_8_27b_default/_ex1.txt').read()
grid,rows,cols,vid,pos,N,ports,free_set,free,need,ff,forced=build(data)
M=len(ff); floc={i:k for k,i in enumerate(free)}; L=len(free)
fadj=collections.defaultdict(list)
for ei,(a,b) in enumerate(ff):
    fadj[floc[a]].append((floc[b],ei)); fadj[floc[b]].append((floc[a],ei))
total_ff=N-len(forced)
need_local=[need[free[i]] for i in range(L)]
print('need sum',sum(need_local),'total_ff',total_ff)
# pure degree-2 propagate (no union), return complete dec or INCOMPLETE
def prop(dec):
    degf=[0]*L; active=[True]*M; d=dict(dec)
    for ei in range(M):
        if ei in dec:
            active[ei]=False
            if dec[ei]: a,b=ff[ei]; degf[floc[a]]+=1; degf[floc[b]]+=1
    wl=collections.deque(range(L)); ok=True
    while wl:
        i=wl.popleft()
        oc=degf[i]; ac=sum(1 for (j,ei) in fadj[i] if active[ei]); rem=need_local[i]-oc
        if rem<0 or rem>ac: ok=False;break
        if rem==0:
            for (j,ei) in fadj[i]:
                if active[ei]: active[ei]=False; d[ei]=False; wl.append(j)
        elif rem==ac and ac>0:
            for (j,ei) in fadj[i]:
                if active[ei]:
                    active[ei]=False; d[ei]=True; degf[i]+=1; degf[j]+=1; wl.append(j)
    if not ok: return 'CONTRA'
    for ei in range(M):
        if active[ei]: return 'INCOMPLETE'
    return d
res=prop({})
print('prop({}) ->', res if res in ('CONTRA','INCOMPLETE') else 'COMPLETE degree-2 solution found')
# Now full search degree-2 only
result=[None]; nodes=[0]
def search(dec):
    if result[0] is not None: return
    nodes[0]+=1
    r=prop(dict(dec))
    if r=='CONTRA' or r=='INCOMPLETE':
        if r=='INCOMPLETE':
            # branch: pick an active edge
            degf=[0]*L; active=[True]*M; d=dict(dec)
            for ei in range(M):
                if ei in dec:
                    active[ei]=False
                    if dec[ei]: a,b=ff[ei]; degf[floc[a]]+=1; degf[floc[b]]+=1
            be=None
            for ei in range(M):
                if active[ei]: be=ei;break
            if be is None:
                result[0]=d; return
            search(dec | {be:False})
            if result[0] is not None: return
            search(dec | {be:True})
        return
    result[0]=r; return
search({})
print('degree-2 search found:', 'YES' if result[0] else 'NO','nodes',nodes[0])
if result[0]:
    # check if single cycle
    d=result[0]
    on_edges=[ff[ei] for ei in range(M) if d[ei]]
    full=set(frozenset(e) for e in forced)|set(frozenset(e) for e in on_edges)
    p=list(range(N))
    def f(x):
        while p[x]!=x: p[x]=p[p[x]];x=p[x]
        return x
    for e in full:
        a,b=tuple(e);ra,rb=f(a),f(b)
        if ra!=rb:p[ra]=rb
    roots=set(f(i) for i in range(N))
    print('roots',len(roots),'edges',len(full))
