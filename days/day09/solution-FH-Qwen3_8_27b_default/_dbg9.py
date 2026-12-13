import sys, collections
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)
exec(open('days/day09/solution-FH-Qwen3_8_27b_default/_bm.py').read().split('for name,f in')[0])
data=open('inputs/day09/puzzle_input.txt').read()
grid,rows,cols,vid,pos,N,ports,free,free_set,need,ff=build(data)
# Build components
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
# find a size-19 component
for c in comps:
    if len(c)==19:
        target=c;break
mset=set(target)
edges=[(a,b) for (a,b) in ff if a in mset and b in mset]
print('component size',len(target),'ff edges',len(edges),'sum need',sum(need[i] for i in target),'2*edges',2*len(edges))
# print the subgrid
pts=[(pos[i][0],pos[i][1]) for i in target]
rs=sorted(set(p[0] for p in pts));cs=sorted(set(p[1] for p in pts))
for r in range(min(rs),max(rs)+1):
    line=[]
    for cc in range(min(cs),max(cs)+1):
        if vid[r][cc] in mset:
            # mark need
            line.append(str(need[vid[r][cc]]))
        else:
            ch=grid[r][cc]
            line.append(ch if ch!='#' else '#')
    print(''.join(line))
print('need per vertex:',[need[i] for i in target])
# Also count forced fixed edges touching this component
forced_touch=0
for i in target:
    for di in range(4):
        j=ports[i][di]
        if j is None or j in free_set: continue
        op=NEIGHBOR[DIRS[di]][2]
        if op in CONNECTS[pos[j][2]]: forced_touch+=1
print('forced fixed on-edges touching component:',forced_touch)
