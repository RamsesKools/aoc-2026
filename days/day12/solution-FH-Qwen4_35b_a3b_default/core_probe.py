def solve_contracted(rooms, start_rows, M=None):
    """Lazy contracted shortest path.

    `start_rows` is the initial recursive letter grid (list of rows of room
    letters). The map is conceptually expanded `K` times; tiles are addressed
    by (depth, r, c) where depth counts remaining expansions. A tile at depth 0
    is an actual room instance. Neighbours of (d, r, c) come from expanding the
    letter at (r, c) one level.
    """
    if M is None:
        M = internal(rooms)
    INF = float('inf')
    R = len(start_rows); C = len(start_rows[0])

    # depth of the fully-expanded map: determined by T's recursive grid size
    # (all rooms share the same grid size here)
    K = len(rooms[start_rows[0][0]]['g']) - 1

    # node key: (d, r, c, port)
    dist = {}
    dq = []
    # start: W-port of every tile in letter-column 0 of the fully expanded map
    for r in range(R * (C ** K) if False else 0):
        pass

    # Enumerate column-0 tiles of the fully expanded map lazily:
    # these are all tiles (0, R0, 0) where the (R0,0)-th letter of T's grid,
    # expanded K times, is at row r. That set is huge; instead seed from the
    # top-level structure by treating the *whole* expanded column as reachable
    # only via the recursive tree. We seed each depth-0 tile in column 0.
    raise NotImplementedError
