import sys, collections, time
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)
exec(open('days/day09/solution-FH-Qwen3_8_27b_default/_bm.py').read().split('for name,f in')[0])
data=open('inputs/day09/puzzle_input.txt').read()
grid,rows,cols,vid,pos,N,ports,free,free_set,need,ff=build(data)
# build one component of size 19 and inspect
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
        target=c; break
print('component',target)
print('need values:',[need[i] for i in target])
print('sum need =',sum(need[i] for i in target))
loc=[(a,b) for (a,b) in ff if a in set(target) and b in set(target)]
print('num local edges',len(loc))
# pure brute force with no propagation
from itertools import product
on=[False]*len(loc)
cnt=0
def brute():
    global cnt
    for i in range(len(loc)):
        if on[i]: 
            for val in [False]:
                on[i]=val; brute()
            on[i]=True
        else:
            for val in [True,False]:
                on[i]=val; brute()
            on[i]=False
brute()
print('brute count (no prop):',cnt)
# Actually that's wrong recursion. Let me do simple.
