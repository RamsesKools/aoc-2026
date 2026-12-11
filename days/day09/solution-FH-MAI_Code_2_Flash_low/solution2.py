from collections import deque
from pathlib import Path

DIRS = {'|': ((-1,0),(1,0)), '-': ((0,-1),(0,1)),
        'F': ((1,0),(0,1)), '7': ((1,0),(0,-1)),
        'L': ((-1,0),(0,1)), 'J': ((-1,0),(0,-1))}
SHAPES = tuple(DIRS)
IDX = {s:i for i,s in enumerate(SHAPES)}
FULL = (1 << len(SHAPES))-1
BASE = {'|':2,'-':3,'F':5,'7':7,'L':11,'J':13}


def compat(di, sj, dr, dc):
    si = SHAPES[di]
    return ((dr,dc) in DIRS[si]) == ((-dr,-dc) in DIRS[sj])


def solve_loop(grid):
    h,w=len(grid),len(grid[0])
    n=h*w
    domains=[0]*n
    fixed={}
    # Seed every shape that is uniquely deducible from Part One.  This dramatically
    # reduces the remaining ambiguity while preserving the damaged/open cells.
    import sys
    sys.path.insert(0, str(Path(__file__).parent))
    from solution import solve
    _, partial = solve(grid)
    for r,row in enumerate(grid):
        for c,ch in enumerate(row):
            i=r*w+c
            if ch=='#': domains[i]=0
            elif ch=='.': domains[i]=(1<<IDX[partial[r][c]]) if partial[r][c] in DIRS else FULL
            elif ch in DIRS:
                domains[i]=1<<IDX[ch]
                fixed[i]=ch
            elif partial[r][c] in DIRS:
                domains[i]=1<<IDX[partial[r][c]]

    # Neighbor lists only among non-obstruction cells
    neigh=[[] for _ in range(n)]
    for r in range(h):
        for c in range(w):
            i=r*w+c
            if not domains[i]: continue
            for dr,dc in ((-1,0),(1,0),(0,-1),(0,1)):
                rr,cc=r+dr,c+dc
                if 0<=rr<h and 0<=cc<w:
                    j=rr*w+cc
                    if domains[j]: neigh[i].append((j,dr,dc))

    def propagate(ds, initial=None):
        q=deque(initial) if initial is not None else deque()
        if initial is None:
            for i in range(n):
                if ds[i]:
                    for j,dr,dc in neigh[i]: q.append((i,j,dr,dc))
        while q:
            i,j,dr,dc=q.popleft()
            di=ds[i]; dj=ds[j]
            if not di or not dj: continue
            ndi=di
            changed=False
            r,c=divmod(i,w)
            # Re-evaluate each shape against every neighbor, boundary, and obstruction.
            for bi in range(6):
                if di>>bi&1:
                    si=SHAPES[bi]
                    rr,cc=r+dr,c+dc
                    if not (0<=rr<h and 0<=cc<w):
                        if (dr,dc) in DIRS[si]:
                            ndi &= ~(1<<bi); changed=True
                        continue
                    jj=rr*w+cc
                    if not ds[jj]:
                        if (dr,dc) in DIRS[si]:
                            ndi &= ~(1<<bi); changed=True
                    elif not any(ds[jj]>>bj&1 and compat(bi,SHAPES[bj],dr,dc) for bj in range(6)):
                        ndi &= ~(1<<bi); changed=True
            if changed:
                if not ndi: return False
                ds[i]=ndi
                for k,dkr,dkc in neigh[i]:
                    q.append((k,i,-dkr,-dkc))
        # Propagate forced degree-two completion where one side is already determined.
        # After pair constraints, also apply static walls to all cells.
        for i,d in enumerate(ds):
            if not d: continue
            r,c=divmod(i,w)
            ndi=d
            for bi in range(6):
                if d>>bi&1:
                    si=SHAPES[bi]
                    for dr,dc in ((-1,0),(1,0),(0,-1),(0,1)):
                        rr,cc=r+dr,c+dc
                        opens=(dr,dc) in DIRS[si]
                        if not (0<=rr<h and 0<=cc<w):
                            if opens:
                                ndi &= ~(1<<bi)
                        else:
                            jj=rr*w+cc
                            if not ds[jj] and opens:
                                ndi &= ~(1<<bi)
            if not ndi: return False
            ds[i]=ndi
        return True

    def component_ok(ds):
        unseen=set(i for i,d in enumerate(ds) if d)
        # After singleton solution, graph edges connect one-to-one agreement
        start=next(iter(unseen))
        seen=set([start]); stack=[start]
        while stack:
            i=stack.pop()
            bi=(ds[i].bit_length()-1)
            r,c=divmod(i,w)
            for dr,dc in DIRS[SHAPES[bi]]:
                rr,cc=r+dr,c+dc
                if 0<=rr<h and 0<=cc<w:
                    j=rr*w+cc
                    if ds[j] and j not in seen:
                        seen.add(j); stack.append(j)
        return len(seen)==len(unseen)

    nodes=0
    def dfs(ds):
        nonlocal nodes
        nodes+=1
        if nodes % 10000 == 0:
            print("nodes",nodes,flush=True)
        if not propagate(ds): return None
        best=-1; best_count=7
        for i,d in enumerate(ds):
            if d and d&(d-1) and (d.bit_count()<best_count):
                best=i; best_count=d.bit_count()
        if best==-1:
            if component_ok(ds): return ds
            return None
        for b in range(6):
            if ds[best]>>b&1:
                nd=ds.copy(); nd[best]=1<<b
                ans=dfs(nd)
                if ans is not None: return ans
        return None

    print("starting search", sum(d and d&(d-1) for d in domains), flush=True)
    ans=dfs(domains)
    if ans is None: return None, None
    board=[]
    for r in range(h):
        row=[]
        for c in range(w):
            d=ans[r*w+c]
            row.append(SHAPES[d.bit_length()-1] if d else '#')
        board.append(row)
    total=sum(BASE[ch]*(1+r+1000*c) for r,row in enumerate(board) for c,ch in enumerate(row) if ch!='#')
    return total,board,nodes


def main():
    import sys
    path=Path(sys.argv[1])
    ans=solve_loop(path.read_text().splitlines())
    print(ans[0])

if __name__=='__main__': main()
