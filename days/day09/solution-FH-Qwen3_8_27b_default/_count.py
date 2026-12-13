import sys, collections
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
# patch solve_part2 to return undetermined info
exec(code)
def analyze_und(data):
    raw=data.splitlines(); cols=max(len(l) for l in raw)
    grid=[list(l.ljust(cols)) for l in raw]; part1_deduce(grid); rows=len(grid)
    vid=[[None]*cols for _ in range(rows)];pos=[]
    for r in range(rows):
        for c in range(cols):
            if grid[r][c]!='#': vid[r][c]=len(pos);pos.append([r,c,grid[r][c]])
    N=len(pos); ports=[[None]*4 for _ in range(N)]
    for i,(r,c,sh) in enumerate(pos):
        for di,d in enumerate(DIRS):
            dr,dc,op=NEIGHBOR[d];nr,nc=r+dr,c+dc
            if 0<=nr<rows and 0<=nc<cols and grid[nr][nc]!='#': ports[i][di]=vid[nr][nc]
    free_set=set(i for i in range(N) if pos[i][2]=='.'); free=[i for i in range(N) if i in free_set]
    F=len(free);fidx={i:k for k,i in enumerate(free)}
    ff=[];fvedges=collections.defaultdict(list)
    for i in free:
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j is None: continue
            if j in free_set and i<j:
                ei=len(ff);ff.append((i,j));fvedges[fidx[i]].append((fidx[j],ei));fvedges[fidx[j]].append((fidx[i],ei))
    M=len(ff);need=[2]*F;active=[True]*M;on=[False]*M;decided=[None]*M
    for i in free:
        for di,d in enumerate(DIRS):
            j=ports[i][di]
            if j is None or j in free_set: continue
            op=NEIGHBOR[d][2]
            if op in CONNECTS[pos[j][2]]: need[fidx[i]]-=1
    avail=[len(fvedges[k]) for k in range(F)]
    def vstats(k):
        on_c=0;act=0
        for (oj,ei) in fvedges[k]:
            if not active[ei]:
                if on[ei]:on_c+=1
            else:act+=1
        return on_c,act
    q=collections.deque()
    for k in range(F):
        oc,ac=vstats(k)
        if need[k]-oc==0 or need[k]-oc==ac: q.append(k)
    steps=0
    while q:
        steps+=1
        if steps>50000000: print("steps overflow");return
        k=q.popleft();oc,ac=vstats(k);rem=need[k]-oc
        if rem<0 or rem>ac: print("bad");return
        if rem==0:
            for (oj,ei) in fvedges[k]:
                if active[ei]: active[ei]=False;on[ei]=False;decided[ei]=False
            for (oj,ei) in fvedges[k]:
                if not active[ei]:q.append(oj)
        elif rem==ac:
            for (oj,ei) in fvedges[k]:
                if active[ei]: active[ei]=False;on[ei]=True;decided[ei]=True
            for (oj,ei) in fvedges[k]:
                if not active[ei]:q.append(oj)
    und=[e for e in range(M) if active[e]]
    return N,F,M,len(und),und,ff,free,need,avail

for name,f in [('ex1','days/day09/solution-FH-Qwen3_8_27b_default/_ex1.txt'),('ex3','days/day09/solution-FH-Qwen3_8_27b_default/_ex3.txt'),('real','inputs/day09/puzzle_input.txt')]:
    r=analyze_und(open(f).read())
    print(name,'N',r[0],'F',r[1],'M',r[2],'undetermined',r[3])
