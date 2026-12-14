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
text=open('inputs/day12/puzzle_input.txt').read()
rooms=parse_rooms(text)
mid=9
for c,r in rooms.items():
    s=r['shape']; n=len(s)
    ns=[j for j in range(n) if s[0][j]=='.']; sS=[j for j in range(n) if s[n-1][j]=='.']
    wS=[i for i in range(n) if s[i][0]=='.']; eS=[i for i in range(n) if s[i][n-1]=='.']
    flag=""
    if len(ns)!=1 or ns[0]!=mid: flag+=" N!"
    if len(sS)!=1 or sS[0]!=mid: flag+=" S!"
    if len(wS)!=1 or wS[0]!=mid: flag+=" W!"
    if len(eS)!=1 or eS[0]!=mid: flag+=" E!"
    if flag: print(c, "N",ns,"S",sS,"W",wS,"E",eS, flag)
print("checked", len(rooms), "rooms; only non-standard printed above")
tsizes=set(len(r['template']) for r in rooms.values())
ssizes=set(len(r['shape']) for r in rooms.values())
print("template sizes:",tsizes,"shape sizes:",ssizes)
print("T template distinct chars:", set(ch for row in rooms['T']['template'] for ch in row))
# Is there a 0-expansion full BFS = 1224 sanity; count '.' in leftmost col of full k=0
