import sys, collections
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)

def build(data):
    raw=data.splitlines(); cols=max(len(l) for l in raw); grid=[list(l.ljust(cols)) for l in raw]; part1_deduce(grid); rows=len(grid)
    vid=[[None]*cols for _ in range(rows)];pos=[]
    for r in range(rows):
        for c in range(cols):
            if grid[r][c]!='#': vid[r][c]=len(pos);pos.append([r,c,grid[r][c]])
    N=len(pos);ports=[[None]*4 for _ in range(N)]
    for i,(r,c,sh) in enumerate(pos):
        for di,d in enumerate(DIRS):
            dr,dc,op=NEIGHBOR[d];nr,nc=r+dr,c+dc
            if 0<=nr<rows and 0<=nc<cols and grid[nr][nc]!='#': ports[i][di]=vid[nr][nc]
    free=[i for i in range(N) if pos[i][2]=='.']; free_set=set(free)
    need={i:2 for i in free}
    for i in free:
        for di in range(4):
            j=ports[i][di]
            if j is None or j in free_set: continue
            op=NEIGHBOR[DIRS[di]][2]
            if op in CONNECTS[pos[j][2]]: need[i]-=1
    ff=[]
    for i in free:
        for di in range(4):
            j=ports[i][di]
            if j in free_set and i<j: ff.append((i,j))
    return grid,rows,cols,vid,pos,N,ports,free,free_set,need,ff

def count_bmatchings(members, need, ff, cap=3):
    mset=set(members)
    loc=[(a,b) for (a,b) in ff if a in mset and b in mset]
    M=len(loc)
    adj=collections.defaultdict(list)
    for ei,(a,b) in enumerate(loc):
        adj[a].append((b,ei));adj[b].append((a,ei))
    degreq={i:need[i] for i in members}
    avail={i:len(adj[i]) for i in members}
    # feasibility
    for i in members:
        if degreq[i]<0 or degreq[i]>avail[i]: return 0
    on=[False]*M
    cnt=[0]
    # order vertices by smallest avail first for propagation
    # recursive with propagation
    def rec():
        if cnt[0]>=cap: return
        # pick a vertex to force
        best=None
        for i in members:
            ac=sum(1 for (j,ei) in adj[i] if not on[ei] and (not forced_off[ei]))
            # we need to know active; track via on and off
        # simpler: track need_left
        return
    # implement with need_left and active using a clean recursion
    need_left=dict(degreq)
    active=[True]*M
    def prop():
        changed=True
        while changed:
            changed=False
            for i in members:
                nc=sum(1 for (j,ei) in adj[i] if not active[ei] and on[ei])
                ac=sum(1 for (j,ei) in adj[i] if active[ei])
                rem=need_left[i]-nc
                if rem<0 or rem>ac: return False
                if rem==0:
                    for (j,ei) in adj[i]:
                        if active[ei]:
                            active[ei]=False; on[ei]=False; changed=True
                elif rem==ac and ac>0:
                    for (j,ei) in adj[i]:
                        if active[ei]:
                            active[ei]=False; on[ei]=True; changed=True
        return True
    def solve():
        if cnt[0]>=cap: return
        # find active edge
        be=None
        for ei in range(M):
            if active[ei]:
                be=ei;break
        if be is None:
            cnt[0]+=1
            return
        # try on
        for val in (True,False):
            save_on=[on[e] for e in range(M)]; save_act=[active[e] for e in range(M)]
            active[be]=False; on[be]=val
            if val:
                a,b=loc[be]; need_left[a]-=1; need_left[b]-=1
            ok=prop()
            if ok: solve()
            on[:]=save_on; active[:]=save_act
            if val:
                a,b=loc[be]; need_left[a]+=1; need_left[b]+=1
    solve()
    return cnt[0]

for name,f in [('ex1','days/day09/solution-FH-Qwen3_8_27b_default/_ex1.txt'),('ex3','days/day09/solution-FH-Qwen3_8_27b_default/_ex3.txt')]:
    grid,rows,cols,vid,pos,N,ports,free,free_set,need,ff=build(open(f).read())
    # components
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
    print(name,'num comps',len(comps))
    dist=collections.Counter()
    for c in comps:
        n=count_bmatchings(c,need,ff,cap=3)
        dist[n]+=1
        if len(c)>=4:
            print('  comp size',len(c),'bmatchings(capped3):',n)
    print('distribution of bmatching-counts:', dict(sorted(dist.items())))
