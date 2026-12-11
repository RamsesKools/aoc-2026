import re, sys
def press(v, b):
    if b == 'oct': return int(oct(v)[2:])
    if b == 'bksp': return v // 10
    if b[0] == '*': return v * int(b[1:])
    if b[0] == '/': return v // int(b[1:])
    if '->' in b:
        a, c = b.split('->'); return int(str(v).replace(a, c))
    return int(b) if v == 0 else int(str(v) + b)
def solve(text, n=3):
    bs = re.findall(r'\[([^\]]+)\]', text)
    seen = {0}; cur = {0}
    for _ in range(n):
        cur = {press(v, b) for v in cur for b in bs}; seen |= cur
    return sum(seen)
assert solve("[9] [*9] [/2] [1->9] [oct] [bksp]") == 4268
print(solve(open(sys.argv[1] if len(sys.argv) > 1 else 'inputs/day05/puzzle_input.txt').read()))
def solve2(text):
    bs = re.findall(r'\[([^\]]+)\]', text)
    seen = {0}; st = [0]
    while st:
        v = st.pop()
        for b in bs:
            w = press(v, b)
            if w < 10000 and w not in seen: seen.add(w); st.append(w)
    return sum(seen)
assert solve2("[9] [*9] [/2] [1->9] [oct] [bksp]") == 35332647
print(solve2(open(sys.argv[1] if len(sys.argv) > 1 else 'inputs/day05/puzzle_input.txt').read()))
