from collections import deque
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
def build_full(rooms,n_exp):
    grid=[list(row) for row in rooms['T']['template']]
    bsz=len(rooms[next(iter(rooms))]['template'])
    for _ in range(n_exp):
        H=len(grid);W=len(grid[0]);ng=[[None]*(W*bsz) for _ in range(H*bsz)]
        for yy in range(H):
            for xx in range(W):
                tmpl=rooms[grid[yy][xx]]['template']
                for i in range(bsz):
                    for j in range(bsz):
                        ng[yy*bsz+i][xx*bsz+j]=tmpl[i][j]
        grid=ng
    H=len(grid);W=len(grid[0]);ssize=len(rooms[next(iter(rooms))]['shape'])
    full=[['#']*(W*ssize) for _ in range(H*ssize)]
    for yy in range(H):
        for xx in range(W):
            shape=rooms[grid[yy][xx]]['shape']
            for i in range(ssize):
                srow=shape[i]; fr=full[yy*ssize+i]
                for j in range(ssize): fr[xx*ssize+j]=srow[j]
    return full
def bfs_lr(full):
    H=len(full);W=len(full[0])
    dist=[[-1]*W for _ in range(H)]; dq=deque()
    for y in range(H):
        if full[y][0]=='.': dist[y][0]=0; dq.append((y,0))
    while dq:
        y,x=dq.popleft()
        if x==W-1: return dist[y][x]
        for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
            ny,nx=y+dy,x+dx
            if 0<=ny<H and 0<=nx<W and full[ny][nx]=='.' and dist[ny][nx]==-1:
                dist[ny][nx]=dist[y][x]+1; dq.append((ny,nx))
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
for k in [4,5,6]:
    full=build_full(rooms,k)
    print(f"example full BFS {k} expansions: {bfs_lr(full)}  grid {len(full)}x{len(full[0])}")
