import sys, collections
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)
exec(open('days/day09/solution-FH-Qwen3_8_27b_default/_bm.py').read().split('for name,f in')[0])
data=open('inputs/day09/puzzle_input.txt').read()
grid,rows,cols,vid,pos,N,ports,free,free_set,need,ff=build(data)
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
target=[c for c in comps if len(c)==19][0]
mset=set(target)
edges=[(a,b) for (a,b) in ff if a in mset and b in mset]
# Independent b-matching: backtracking over edges, degree constraint
deg={i:0 for i in mset}; cnt=[0]
def rec(k):
    if cnt[0]>0: return
    if k==len(edges):
        ok=all(deg[i]==need[i] for i in mset)
        if ok: cnt[0]+=1
        return
    a,b=edges[k]
    # on
    if deg[a]<need[a] and deg[b]<need[b]:
        deg[a]+=1;deg[b]+=1;rec(k+1);deg[a]-=1;deg[b]-=1
    # off
    rec(k+1)
rec(0)
print('b-matching exists:',cnt[0]>0,'(counted',cnt[0],')')
# Also check: is it a tree? edges vs vertices
print('vertices',len(mset),'edges',len(edges))
# try to find any matching at all (ignore degree, just check connectivity / feasibility)
# Check Hall-like: each vertex reachable
# print adjacency
for i in sorted(mset, key=lambda x:need[x]):
    print(i,'need',need[i],'adj',[ (need[j] if j in mset else 'FIX',pos[j][2] if j not in mset else '') for j in adj[i]])
