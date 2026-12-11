import sys,re
def press(v,b):
    if b=='oct': return int(oct(v)[2:])
    if b=='bksp': return v//10
    if b.startswith('*'): return v*int(b[1:])
    if b.startswith('/'): return v//int(b[1:])
    if '->' in b:
        a,c=b.split('->'); return int(str(v).replace(a,c))
    return int(b) if v==0 else int(str(v)+b)
def solve(text):
    bs=re.findall(r'\[([^\]]+)\]',text)
    seen={0};fr={0}
    for _ in range(3):
        fr={press(v,b) for v in fr for b in bs}
        seen|=fr
    return sum(seen)
if __name__=='__main__':
    print(solve("[9] [*9] [/2] [1->9] [oct] [bksp]") if len(sys.argv)>1 else solve(open('inputs/day05/puzzle_input.txt').read()))
