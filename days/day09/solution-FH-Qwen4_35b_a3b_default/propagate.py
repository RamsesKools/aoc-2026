"""Deduce the loop by propagating which directions each trace may use."""
from solve import BASE, DIRS, OPP, PIECES


def propagate(rows):
    """Return the repaired grid, or None when it cannot be repaired.

    Every free cell is part of the loop, so it uses exactly two of its four
    directions. A known trace fixes its two directions; a damaged trace keeps
    the directions its neighbours do not rule out. When only two directions are
    left, the shape is decided and the neighbours have to reach back.
    """
    height = len(rows)
    width = len(rows[0])
    # allowed[cell]: directions the trace at cell may still use
    allowed = {}
    for r in range(height):
        for c in range(width):
            if rows[r][c] == "#":
                continue
            options = set()
            for d in DIRS:
                rr, cc = r + DIRS[d][0], c + DIRS[d][1]
                if 0 <= rr < height and 0 <= cc < width and rows[rr][cc] != "#":
                    options.add(d)
            allowed[(r, c)] = set(options)
    for r in range(height):
        for c in range(width):
            if rows[r][c] in BASE:
                allowed[(r, c)] = set(PIECES[rows[r][c]])

    changed = True
    while changed:
        changed = False
        for cell in list(allowed):
            r, c = cell
            keep = allowed[cell]
            if len(keep) < 2:
                return None
            if len(keep) == 2:
                # both directions are used, so neighbours must reach back
                for d in keep:
                    rr, cc = r + DIRS[d][0], c + DIRS[d][1]
                    neighbour = (rr, cc)
                    if rows[rr][cc] in BASE:
                        if OPP[d] not in PIECES[rows[rr][cc]]:
                            return None
                    else:
                        if OPP[d] not in allowed[neighbour]:
                            return None
                        if len(allowed[neighbour]) > 2:
                            allowed[neighbour] = {OPP[d]}
                            changed = True
                if rows[r][c] not in (".", shape_of(keep)):
                    return None
            else:
                # drop directions a known neighbour refuses
                for d in list(keep):
                    rr, cc = r + DIRS[d][0], c + DIRS[d][1]
                    if rows[rr][cc] in BASE and OPP[d] not in PIECES[rows[rr][cc]]:
                        keep.discard(d)
                        changed = True
                if len(keep) < 2:
                    return None
    if any(len(keep) != 2 for keep in allowed.values()):
        return None
    grid = [["#" for _ in range(width)] for _ in range(height)]
    for (r, c), keep in allowed.items():
        grid[r][c] = shape_of(keep)
    return grid


def shape_of(keep):
    pair = tuple(sorted(keep))
    if pair == ("d", "u"):
        return "|"
    if pair == ("l", "r"):
        return "-"
    return {("d", "l"): "7", ("d", "r"): "F",
            ("l", "u"): "J", ("r", "u"): "L"}[pair]
