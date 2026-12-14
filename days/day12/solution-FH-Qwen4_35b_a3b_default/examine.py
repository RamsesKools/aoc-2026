import re, sys
from collections import deque

def parse_rooms(text):
    rooms = {}
    order = []
    lines = text.split('\n')
    i = 0
    while i < len(lines):
        m = re.match(r'^Room "(.)":$', lines[i])
        if m:
            cur = m.group(1); order.append(cur); i += 1
            while i < len(lines) and not lines[i].strip(): i += 1
            gl = []
            while i < len(lines) and lines[i].strip():
                gl.append(lines[i]); i += 1
            while i < len(lines) and not lines[i].strip(): i += 1
            ml = []
            while i < len(lines) and lines[i].strip():
                ml.append(lines[i]); i += 1
            rooms[cur] = {'g': gl, 'm': ml}
        else:
            i += 1
    return rooms, order

def rooms_in_input(text):
    # detect the room letters used inside recursive grids
    names = set()
    for line in text.split('\n'):
        if re.match(r'^[A-Za-z0-9]+$', line) and set(line) - set('#.'):
            names |= set(line)
    return names

txt = open('inputs/day12/puzzle_input.txt').read()
rooms, order = parse_rooms(txt)
allchars = rooms
print("rooms:", order)
letters = set(''.join(allchars))
print("all chars used:", sorted(letters))
print("chars not a room:", sorted(letters - set(order)))

# adjacency structure of the 19x19 recursive grids
from collections import defaultdict
adj = defaultdict(set)
for c, r in rooms.items():
    for row in r['g']:
        for ch in row:
            if ch != c:
                adj[c].add(ch)
for c in order:
    print(c, len(adj[c]), sorted(adj[c])[:6], '...')
