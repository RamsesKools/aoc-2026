import sys, collections, time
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
print('num comps',len(comps),'free',len(free))
t0=time.time()
mult=0
fails=0
for idx,c in enumerate(comps):
    n=count_bmatchings(c,need,ff,cap=3)
    if n==0: fails+=1; print('COMP',idx,'size',len(c),'NO b-matching!')
    elif n>1: mult+=1; print('COMP',idx,'size',len(c),'MULTIPLE',n)
    if time.time()-t0>60:
        print('timeup at',idx,'/',len(comps)); break
print('time',time.time()-t0,'mult',mult,'fails',fails,'processed',idx+1,'/',len(comps))
