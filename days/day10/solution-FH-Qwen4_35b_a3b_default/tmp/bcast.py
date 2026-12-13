from collections import deque
import sys

DIRS = {'U': (0, -1), 'D': (0, 1), 'L': (-1, 0), 'R': (1, 0)}


def parse(grid_text):
    rows = grid_text.split('\n')
    walk = set()
    robots = []
    shelters = set()
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c in '.S@':
                walk.add((x, y))
            if c == 'S':
                shelters.add((x, y))
            if c == '@':
                robots.append((x, y))
    return rows, walk, sorted(robots), shelters


def step(state, d, walk):
    dx, dy = DIRS[d]
    new = []
    for (x, y) in state:
        nx, ny = x + dx, y + dy
        new.append((nx, ny) if (nx, ny) in walk else (x, y))
    return tuple(sorted(new))


def broadcast_bfs(walk, robots, shelters, cap=2_000_000):
    start = tuple(sorted(robots))
    dist = {start: 0}
    q = deque([start])
    while q:
        state = q.popleft()
        d = dist[state]
        if set(state) == shelters:
            return d
        for name in DIRS:
            ns = step(state, name, walk)
            if ns not in dist:
                dist[ns] = d + 1
                q.append(ns)
        if len(dist) > cap:
            return 'cap'
    return None


if __name__ == '__main__':
    txt = open('days/day10/part1.md').read()
    block = txt.split('```text')[1].split('```')[0]
    regions = [r for r in block.split('\n\n') if r.strip()]
    for i, text in enumerate(regions, 1):
        rows, walk, robots, shelters = parse(text)
        ans = broadcast_bfs(walk, robots, shelters)
        print(f'example region {i}: {len(robots)} robots -> {ans}')
