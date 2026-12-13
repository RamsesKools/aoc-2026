import sys, collections, time
sys.setrecursionlimit(100000)
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)

def bmatch(comp, need, loc, cap=3, nodecap=2000000):
    L=len(loc)
    adj=collections.defaultdict(list)
    for ei,(a,b) in enumerate(loc):
        adj[a].append((b,ei)); adj[b].append((a,ei))
    degc={v:0 for v in need}
    avail={v:len(adj[v]) for v in need}
    on=[None]*L
    q=collections.deque()
    def propagate():
        # queue vertices that may force
        for v in need: q.append(v)
        while q:
            v=q.popleft()
            oc=degc[v]; ac=avail[v]
            rem=need[v]-oc
            if rem<0 or rem>ac: return False
            if rem==0:
                for (j,ei) in adj[v]:
                    if on[ei] is True: continue
                    on[ei]=False
                    avail[v]-=1; avail[j]-=1
                    q.append(j)
            elif rem==ac and ac>0:
                for (j,ei) in adj[v]:
                    if on[ei] is True: continue
                    on[ei]=True
                    degc[v]+=1; degc[j]+=1
                    avail[v]-=1; avail[j]-=1
                    q.append(j)
        return True
    sols=[]; nodes=[0]
    def search():
        if len(sols)>=cap: return
        nodes[0]+=1
        if nodes[0]>nodecap: return
        if not propagate(): return
        # find an undecided edge to branch
        be=None; bestkey=None
        for ei in range(L):
            if on[ei] is None:
                a,b=loc[ei]
                key=min(avail[a],avail[b])
                if bestkey is None or key<bestkey:
                    bestkey=key; be=ei
        if be is None:
            # all decided; verify degrees
            ok=all(degc[v]==need[v] for v in need)
            if ok: sols.append(on[:])
            return
        a,b=loc[be]
        for val in (True,False):
            # snapshot
            save=[on[e] for e in range(L)]
            save_deg=degc.copy(); save_av=avail.copy()
            on[be]=val
            if val:
                if degc[a]>=need[a] or degc[b]>=need[b]:
                    on[be]=None
                else:
                    degc[a]+=1; degc[b]+=1
                    q.extend([a,b])
                    if propagate(): search()
            else:
                if degc[a]+avail[a]-1<need[a] or degc[b]+avail[b]-1<need[b]:
                    on[be]=None
                else:
                    q.extend([a,b])
                    if propagate(): search()
            on[:]=save; degc.update(save_deg); avail.update(save_av)
            if len(sols)>=cap: return
    search()
    return sols

data=open('inputs/day09/puzzle_input.txt').read()
raw=data.splitlines();cols=max(len(l) for l in raw);grid=[list(l.ljust(cols)) for l in raw];part1_deduce(grid);rows=len(grid)
vid=[[None]*cols for _ in range(rows)];pos=[]
for r in range(rows):
    for c in range(cols):
        if grid[r][c]!='#': vid[r][c]=len(pos);pos.append([r,c,grid[r][c]])
N=len(pos);ports=[[None]*4 for _ in range(N)]
for i,(r,c,sh) in enumerate(pos):
    for di,d in enumerate(DIRS):
        dr,dc,op=NEIGHBOR[d];nr,nc=r+dr,c+dc
        if 0<=nr<rows and 0<=nc<cols and grid[nr][nc]!='#': ports[i][di]=vid[nr][nc]
free_set=set(i for i in range(N) if pos[i][2]=='.');free=[i for i in free_set]
need={i:2 for i in free}
for i in free:
    for di,d in enumerate(DIRS):
        j=ports[i][di]
        if j is None or j in free_set: continue
        op=NEIGHBOR[d][2]
        if op in CONNECTS[pos[j][2]]: need[i]-=1
ff=[]
for i in free:
    for di,d in enumerate(DIRS):
        j=ports[i][di]
        if j in free_set and i<j: ff.append((i,j))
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
t0=time.time();nu=0;nu_info=[]
for comp in comps:
    mset=set(comp)
    loc=[(a,b) for (a,b) in ff if a in mset and b in mset]
    sols=bmatch(comp,need,loc,cap=3,nodecap=5000000)
    if len(sols)>1: nu+=1; nu_info.append((len(comp),len(sols)))
    if time.time()-t0>60: print('timeup',nu);break
print('non-unique comps',nu,'of',len(comps),sorted(nu_info)[:20])
