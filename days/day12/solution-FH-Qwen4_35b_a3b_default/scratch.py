import re, sys
from collections import deque

def parse(text):
    rooms={}
    lines=text.split('\n')
    i=0
    while i<len(lines):
        m=re.match(r'^Room "(.)":$', lines[i])
        if m:
            cur=m.group(1); i+=1
            while i<len(lines) and not lines[i].strip(): i+=1
            gl=[]
            while i<len(lines) and lines[i].strip(): gl.append(lines[i]); i+=1
            while i<len(lines) and not lines[i].strip(): i+=1
            ml=[]
            while i<len(lines) and lines[i].strip(): ml.append(lines[i]); i+=1
            rooms[cur]={'g':gl,'m':ml}
        else: i+=1
    return rooms

def tile(rooms, ch):
    """Return (grid, offsets). grid: HxH list of str, offsets: list of (dy,dx)."""
    r=rooms[ch]
    if 'g' in r and False: pass
    gl, ml = r['g'], r['m']
    if len(gl)==len(ml)==5 and all(len(x)==5 for x in gl) and gl!=ml:
        pass
    return None

def tile_of(ch, rooms):
    gl, ml = rooms[ch]['g'], rooms[ch]['m']
    if len(gl)==5 and all(len(x)==5 for x in gl) and set(''.join(gl))<=set(rooms):
        # recursive room (small example)
        return gl, None
    return ml, None
