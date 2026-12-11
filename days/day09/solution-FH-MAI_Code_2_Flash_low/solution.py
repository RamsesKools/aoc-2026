from pathlib import Path

DIRS = {
    '|': {( -1, 0), (1, 0)},
    '-': {(0, -1), (0, 1)},
    'F': {(1, 0), (0, 1)},
    '7': {(1, 0), (0, -1)},
    'L': {( -1, 0), (0, 1)},
    'J': {( -1, 0), (0, -1)},
}
BASE = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}


def solve(grid):
    h, w = len(grid), len(grid[0])
    board = [list(row) for row in grid]

    # Repeatedly apply the fact that a known tile must connect to a damaged tile
    # on exactly the sides expressed by that tile's shape.
    changed = True
    while changed:
        changed = False
        for r in range(h):
            for c in range(w):
                if board[r][c] != '.':
                    continue
                possible = set(DIRS)
                for dr, dc in ((-1,0),(1,0),(0,-1),(0,1)):
                    rr, cc = r + dr, c + dc
                    nr = rr < 0 or rr >= h or cc < 0 or cc >= w
                    neighbor = None if nr else board[rr][cc]
                    if nr or neighbor == '#':
                        for shape in tuple(possible):
                            if (dr, dc) in DIRS[shape]:
                                possible.remove(shape)
                    elif neighbor != '.':
                        neighbor_opens = (-dr, -dc) in DIRS[neighbor]
                        for shape in tuple(possible):
                            if neighbor_opens:
                                if (dr, dc) not in DIRS[shape]:
                                    possible.remove(shape)
                            else:
                                if (dr, dc) in DIRS[shape]:
                                    possible.remove(shape)
                if len(possible) == 1:
                    board[r][c] = next(iter(possible))
                    changed = True

    total = 0
    for r in range(h):
        for c in range(w):
            if board[r][c] in BASE:
                factor = 1 + r + 1000 * c
                total += BASE[board[r][c]] * factor
    return total, board


def main():
    import sys
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('inputs/day09/puzzle_input.txt')
    grid = path.read_text().splitlines()
    total, board = solve(grid)
    print(total)


if __name__ == '__main__':
    main()
