import sys,re
sys.path.insert(0,__file__.rsplit('/',1)[0])
from solution import press
def solve2(text):
    bs=re.findall(r'\[([^\]]+)\]',text)
    seen={0};st=[0]
    while st:
        v=st.pop()
        for b in bs:
            n=press(v,b)
            if n<10000 and n not in seen: seen.add(n);st.append(n)
    return sum(seen)
if len(sys.argv)>1: print(solve2("[9] [*9] [/2] [1->9] [oct] [bksp]"))
else: print(solve2(open('inputs/day05/puzzle_input.txt').read()))
