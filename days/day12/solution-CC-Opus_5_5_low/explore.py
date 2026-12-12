import sys;from parse import *
rooms=parse(open(sys.argv[1]).read())
for k,(t,m) in rooms.items():
    ds=doors(m); 
    dd=[[bfs(m,a[0]).get(b[0]) for b in ds] for a in ds]
    print(k,len(t),len(m),[a for a in ds],dd)
