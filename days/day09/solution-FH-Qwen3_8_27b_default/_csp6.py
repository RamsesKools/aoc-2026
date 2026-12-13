import sys, collections, time
sys.setrecursionlimit(300000)
src=open('days/day09/solution-FH-Qwen3_8_27b_default/solution.py').read()
code=src.split("if __name__")[0]
exec(code)
exec(open('days/day09/solution-FH-Qwen3_8_27b_default/_bm.py').read().split('for name,f in')[0])

def solve_degree(data):
    grid,rows,cols,vid,pos,N,ports,free,free_set,need,ff=build(data)
    M=len(ff); floc={i:k for k,i in enumerate(free)}; L=len(free)
    fadj=collections.defaultdict(list)
    for ei,(a,b) in enumerate(ff):
        fadj[floc[a]].append((floc[b],ei));fadj[floc[b]].append((floc[a],ei))
    lneed=[need[i] for i in free]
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
                    if active[ei]: active[ei]=False; on[ei]=True; degf[i]+=1; degf[j]+=1; q.append(j)
        return True
    cnt=[0]; sols=[]
    def search():
        if cnt[0]>=2: return
        if not propagate(): return
        be=None
        for ei in range(M):
            if active[ei]: be=ei; break
        if be is None:
            cnt[0]+=1
            sols.append(on[:])
            return
        a,b=ff[be]; fa,fb=floc[a],floc[b]
        for val in (False,True):
            on[be]=val; active[be]=False
            if val: degf[fa]+=1; degf[fb]+=1
            q.extend([fa,fb])
            if propagate(): search()
            active[be]=True; degf[fa]-=1 if val else 0; degf[fb]-=1 if val else 0
            if cnt[0]>=2: return
    for i in range(L): q.append(i)
    search()
    return cnt[0], sols

for name,f in [('ex1','days/day09/solution-FH-Qwen3_8_27b_default/_ex1.txt'),('ex3','days/day09/solution-FH-Qwen3_8_27b_default/_ex3.txt')]:
    c,sols=solve_degree(open(f).read())
    print(name,'degree-2 solutions found (cap2):',c)

print("=== REAL INPUT ===")
data=open('inputs/day09/puzzle_input.txt').read()
c,sols=solve_degree(data)
print('degree-2 solutions found (cap2):',c)
