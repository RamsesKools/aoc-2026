import sys
sys.setrecursionlimit(10000)
def parse_rooms(text):
    rooms={}; lines=text.strip().split('\n'); i=0
    while i<len(lines):
        if lines[i].startswith('Room "'):
            name=lines[i][6]; i+=1
            while i<len(lines) and lines[i].strip()=='':i+=1
            template=[]
            while i<len(lines) and lines[i].strip()!='':
                template.append(list(lines[i].strip())); i+=1
            while i<len(lines) and lines[i].strip()=='':i+=1
            shape=[]
            while i<len(lines) and lines[i].strip()!='':
                shape.append(list(lines[i].strip())); i+=1
            rooms[name]={'template':template,'shape':shape}
        else: i+=1
    return rooms
def build_full_flat(rooms,n_exp):
    # build full grid as list of bytearrays for BFS
    grid=[list(row) for row in rooms['T']['template']]
    bsz=len(rooms[next(iter(rooms))]['template'])
    for _ in range(n_exp):
        H=len(grid);W=len(grid[0]);ng=[[None]*(W*bsz) for _ in range(H*bsz)]
        for yy in range(H):
            for xx in range(W):
                tmpl=rooms[grid[yy][xx]]['template']
                for i in range(bsz):
                    ri=yy*bsz+i
                    for j in range(bsz):
                        ng[ri][xx*bsz+j]=tmpl[i][j]
        grid=ng
    H=len(grid);W=len(grid[0]);ssize=len(rooms[next(iter(rooms))]['shape'])
    FW=W*ssize; FH=H*ssize
    # build flat bytearray
    flat=bytearray([ord('#')]*(FH*FW))
    for yy in range(H):
        for xx in range(W):
            shape=rooms[grid[yy][xx]]['shape']
            for i in range(ssize):
                srow=shape[i]; fr=yy*ssize+i
                for j in range(ssize):
                    flat[fr*FW+xx*ssize+j]=ord(srow[j])
    return flat, FH, FW
def bfs_lr(flat,FH,FW):
    from collections import deque
    dist=[-1]*(FH*FW); dq=deque()
    for y in range(FH):
        idx=y*FW
        if flat[idx]==46:  # '.'
            dist[idx]=0; dq.append(idx)
    while dq:
        p=dq.popleft(); y=p//FW; x=p%FW
        if x==FW-1:
            return dist[p]
        if y>0:
            q=p-FW
            if flat[q]==46 and dist[q]<0: dist[q]=dist[p]+1; dq.append(q)
        if y<FH-1:
            q=p+FW
            if flat[q]==46 and dist[q]<0: dist[q]=dist[p]+1; dq.append(q)
        if x>0:
            q=p-1
            if flat[q]==46 and dist[q]<0: dist[q]=dist[p]+1; dq.append(q)
        if x<FW-1:
            q=p+1
            if flat[q]==46 and dist[q]<0: dist[q]=dist[p]+1; dq.append(q)
    return -1
ex='''Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##
'''
rooms=parse_rooms(ex)
for k in [0,1,2,3,4,5,6]:
    flat,FH,FW=build_full_flat(rooms,k)
    print(f"example full BFS {k} recursive: {bfs_lr(flat,FH,FW)}  grid {FH}x{FW}")
