from pathlib import Path
import itertools, sys
sys.setrecursionlimit(100000)

DIRS={"|":((-1,0),(1,0)),"-":((0,-1),(0,1)),"F":((1,0),(0,1)),"7":((1,0),(0,-1)),"L":((-1,0),(0,1)),"J":((-1,0),(0,-1))}
D4=((-1,0),(1,0),(0,-1),(0,1))
OPP={(-1,0):(1,0),(1,0):(-1,0),(0,-1):(0,1),(0,1):(0,-1)}


def solve_grid(grid):
    b=[list(r) for r in grid]; R=len(b); C=len(b[0])
    while True:
        changed=False
        for r in range(R):
            for c in range(C):
                if b[r][c]!='.': continue
                possible=set(DIRS)
                for s in tuple(possible):
                    ds=set(DIRS[s]); ok=True
                    for dr,dc in D4:
                        nr,nc=r+dr,c+dc; con=(dr,dc) in ds
                        if nr<0 or nr>=R or nc<0 or nc>=C:
                            if con: ok=False; break
                        elif b[nr][nc]=='#':
                            if con: ok=False; break
                        elif b[nr][nc]!='.':
                            if con != ((-dr,-dc) in DIRS[b[nr][nc]]): ok=False; break
                    if not ok: possible.remove(s)
                if len(possible)==1:
                    b[r][c]=next(iter(possible)); changed=True
        if not changed: return b


def print_time(b):
    base={"|":2,"-":3,"F":5,"7":7,"L":11,"J":13}
    return sum(base[t]*(1+r+1000*c) for r,row in enumerate(b) for c,t in enumerate(row) if t in base)


class DPLL:
    def __init__(self,clauses): self.clauses=[tuple(set(c)) for c in clauses if c]
    def simplify(self,a):
        a=dict(a)
        while True:
            changed=False
            bad=False
            for c in self.clauses:
                sat=False; un=[]
                for lit in c:
                    v=abs(lit)
                    if v in a:
                        if (lit>0)==a[v]: sat=True; break
                    else: un.append(lit)
                if sat: continue
                if not un: bad=True; break
                if len(un)==1:
                    lit=un[0]; v=abs(lit); val=lit>0
                    if v in a:
                        if a[v]!=val: bad=True; break
                    else: a[v]=val; changed=True
            if bad:return None
            if not changed:return a
    def solve(self):
        a=self.simplify({})
        return None if a is None else self.search(a)
    def search(self,a):
        counts={}; shortest=None
        for c in self.clauses:
            un=[]; sat=False
            for lit in c:
                v=abs(lit)
                if v in a:
                    if (lit>0)==a[v]:sat=True;break
                else:un.append(lit)
            if sat:continue
            if not un:return None
            if shortest is None or len(un)<len(shortest):shortest=un
            for lit in un:counts[lit]=counts.get(lit,0)+1
        if shortest is None:return a
        lit=max(shortest,key=lambda x:counts.get(x,0)+counts.get(-x,0));v=abs(lit)
        pos=counts.get(v,0);neg=counts.get(-v,0)
        pref=lit>0 if pos>=neg else lit<0
        for val in (pref,not pref):
            trial=self.simplify(dict(a)|{v:val})
            if trial is not None:
                ans=self.search(trial)
                if ans is not None:return ans
        return None


def solve_loop(grid):
    b=solve_grid(grid); R=len(b); C=len(b[0])
    unknown={(r,c) for r in range(R) for c in range(C) if b[r][c]=='.'}
    fixed={(r,c) for r in range(R) for c in range(C) if b[r][c] in DIRS}
    clauses=[]; nv=1; evar={}; pvar={}
    def edge(a,z):
        nonlocal nv
        k=tuple(sorted((a,z)))
        if k not in evar:evar[k]=nv;nv+=1
        return evar[k]
    def port(x,d):
        nonlocal nv
        k=(x,d)
        if k not in pvar:pvar[k]=nv;nv+=1
        return pvar[k]

    # Exact degree 2 for every unknown tile.
    for r,c in unknown:
        candidates=[]
        for dr,dc in D4:
            nr,nc=r+dr,c+dc
            if not (0<=nr<R and 0<=nc<C):continue
            if b[nr][nc]=='#':continue
            if b[nr][nc]=='.':
                candidates.append(edge((r,c),(nr,nc)))
            elif b[nr][nc] in DIRS:
                if OPP[(dr,dc)] in DIRS[b[nr][nc]]:
                    candidates.append(port((r,c),(dr,dc)))
                else:
                    clauses.append((-port((r,c),(dr,dc)),))
        n=len(candidates)
        if n<2:
            raise RuntimeError('Unknown tile has fewer than two trace neighbors')
        # Fixed-neighbor ports must be true/false, but candidates includes one variable each.
        # At least 2: every subset of n-1 candidates cannot all be false.
        for subset in itertools.combinations(candidates,n-1):
            clauses.append(subset)
        # At most 2: every subset of 3 candidates cannot all be true.
        for subset in itertools.combinations(candidates,3):
            clauses.append(tuple(-x for x in subset))

    # Unknown-fixed consistency has already been converted to forced candidate vars.
    # Unknown-unknown edges are exactly shared by both endpoints.

    while True:
        model=DPLL(clauses).solve()
        if model is None:raise RuntimeError('No repaired circuit exists')
        repaired=[row[:] for row in b]; trace=set(fixed)
        for r,c in unknown:
            dirs=[]
            for dr,dc in D4:
                nr,nc=r+dr,c+dc
                if not (0<=nr<R and 0<=nc<C) or b[nr][nc]=='#':continue
                if b[nr][nc]=='.':
                    if model.get(edge((r,c),(nr,nc)),False):dirs.append((dr,dc))
                elif b[nr][nc] in DIRS:
                    if OPP[(dr,dc)] in DIRS[b[nr][nc]]:dirs.append((dr,dc))
            s=next((s for s,ds in DIRS.items() if set(ds)==set(dirs)),None)
            if s is None:raise RuntimeError('Invalid shape degree')
            repaired[r][c]=s;trace.add((r,c))

        adj={x:[] for x in trace}
        for r,c in trace:
            for dr,dc in DIRS[repaired[r][c]]:
                n=(r+dr,c+dc)
                if n in trace:adj[(r,c)].append(n)
        seen=set();components=[]
        for start in trace:
            if start in seen:continue
            comp=set();seen.add(start);stack=[start]
            while stack:
                x=stack.pop();comp.add(x)
                for y in adj[x]:
                    if y not in seen:seen.add(y);stack.append(y)
            components.append(comp)
        if len(components)==1:return repaired

        for comp in components:
            crossing=[]
            for r,c in comp:
                for dr,dc in DIRS[repaired[r][c]]:
                    n=(r+dr,c+dc)
                    if n not in comp and n in trace:
                        if (r,c) in unknown and n in unknown:
                            crossing.append(edge((r,c),n))
                        elif (r,c) in unknown:
                            crossing.append(port((r,c),(dr,dc)))
                        elif n in unknown:
                            crossing.append(port(n,OPP[(dr,dc)]))
            if crossing:clauses.append(tuple(set(crossing)))


def main():
    repo=Path(__file__).resolve().parents[3]
    b=solve_loop((repo/'inputs/day09/puzzle_input.txt').read_text().strip().splitlines())
    print(print_time(b))

if __name__=='__main__':main()
