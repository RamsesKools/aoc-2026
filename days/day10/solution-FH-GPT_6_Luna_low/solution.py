from collections import deque
from pathlib import Path


def solve_region(text):
    rows = text.splitlines()
    cells = {(x, y): char for y, row in enumerate(rows)
             for x, char in enumerate(row) if char in '.@S'}
    robots = [(p, c) for p, c in cells.items() if c == '@']
    shelters = {(p) for p, c in cells.items() if c == 'S'}
    unseen = set(cells)
    total = 0

    while unseen:
        start = next(iter(unseen))
        component = {start}
        queue = deque([start])
        unseen.remove(start)
        while queue:
            x, y = queue.popleft()
            for nxt in ((x+1,y), (x-1,y), (x,y+1), (x,y-1)):
                if nxt in unseen:
                    unseen.remove(nxt)
                    component.add(nxt)
                    queue.append(nxt)
        component_robots = [p for p, _ in robots if p in component]
        component_shelters = shelters & component
        if len(component_robots) != len(component_shelters):
            raise ValueError('A connected component has unequal robot and shelter counts')
        if not component_robots:
            continue
        if len(component_robots) != 1:
            raise ValueError('Expected at most one robot per component')
        source = component_robots[0]
        target = next(iter(component_shelters))
        distances = {source: 0}
        queue = deque([source])
        while queue:
            p = queue.popleft()
            if p == target:
                break
            x, y = p
            for nxt in ((x+1,y), (x-1,y), (x,y+1), (x,y-1)):
                if nxt in component and nxt not in distances:
                    distances[nxt] = distances[p] + 1
                    queue.append(nxt)
        total += distances[target]
    return total


def main():
    path = Path(__file__).resolve().parents[3] / 'inputs/day10/puzzle_input.txt'
    regions = path.read_text().strip().split('\n\n')
    answers = [solve_region(region) for region in regions]
    print('Region costs:', *answers)
    product = 1
    for answer in answers:
        product *= answer
    print('Product:', product)


if __name__ == '__main__':
    main()
