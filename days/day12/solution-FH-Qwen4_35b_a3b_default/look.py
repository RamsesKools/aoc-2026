import re, sys
sys.path.insert(0,'.')
def parse_rooms(text):
    rooms = {}
    lines = text.split('\n')
    i = 0
    while i < len(lines):
        m = re.match(r'^Room "(.)":$', lines[i])
        if m:
            cur = m.group(1); i += 1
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
    return rooms

rooms = parse_rooms(open('inputs/day12/puzzle_input.txt').read())
N = len(next(iter(rooms.values()))['m'])
print('tile size', N)
# render level 0: the recursive map of T is not known; input has no starting room marker!
print('rooms', sorted(rooms))
