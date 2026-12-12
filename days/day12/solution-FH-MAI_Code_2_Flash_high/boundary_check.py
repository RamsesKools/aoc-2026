import re
text=open('inputs/day12/puzzle_input.txt').read();rooms={}
for part in re.split(r'\n\n(?=Room ")',text.strip()):
 m=re.match(r'Room "([^"]+)":\n(.*)',part,re.S)
 if m:
  n=m.group(1);rs,ms=re.split(r'\n\n',m.group(2).strip());rooms[n]=(rs.splitlines(),ms.splitlines())
for n,(r,m) in rooms.items():
 print(n,sum(c=='.' for c in m[0]),sum(c=='.' for c in [x[-1] for x in m]),sum(c=='.' for c in m[-1]),sum(c=='.' for c in [x[0] for x in m]))
