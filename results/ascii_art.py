import html, random


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.cells = [[(" ", "")] * w for _ in range(h)]

    def stamp(self, art, r, c, cls, over=None):
        for i, line in enumerate(art.strip("\n").split("\n")):
            for j, ch in enumerate(line):
                rr, cc = r + i, c + j
                if ch != " " and 0 <= rr < self.h and 0 <= cc < self.w:
                    self.cells[rr][cc] = (ch, (over or {}).get(ch, cls))

    def free(self, r, c):
        return self.cells[r][c][0] == " "

    def text(self):
        return "\n".join("".join(ch for ch, _ in row) for row in self.cells)

    def html(self):
        out = []
        for row in self.cells:
            parts, run, cur = [], "", None
            for ch, cls in row + [("", None)]:
                if cls != cur and run:
                    esc = html.escape(run)
                    parts.append(f'<span class="a-{cur}">{esc}</span>' if cur else esc)
                    run = ""
                cur = cls
                run += ch
            out.append("".join(parts))
        return "\n".join(out)


def height(art):
    return len(art.strip("\n").split("\n"))


TREE_L = r"""
     *
    /|\
   /_o_\
  /o...o\
 /..o.o..\
/o...o...o\
    |||
"""
TREE_M = r"""
   *
  /o\
 /.o.\
/o...o\
  |||
"""
TREE_S = r"""
  /\
 /o \
/_o__\
  ||
"""
HOUSE_L = r"""
   _||
  /__\
 /____\
 |[][]|
 |_n__|
"""
HOUSE_M = r"""
  _||
 /__\
 |_n|
"""
HOUSE_W = r"""
    __
   /__\
  /____\
  |[]_[]|
  |_[]_n|
"""
STAR_BIG = r"""
  |
\ | /
-- * --
/ | \
  |
"""
STAR_MED = r"""
 |
-*-
 |
"""
TRAIN = r"""
    ~  ~
   ~
   _T_      ______________   ______________   ______________
 _/[]  \____|[] [] [] [] []|-|[] [] [] [] []|-|[] [] [] [] []|
|_oo___o____|______________|-|______________|-|______________|
  'o' 'o'o'    'o----o'         'o----o'         'o----o'
"""
TRAIN_OVER = {"o": "w", "~": "w", "[": "y", "]": "y", "'": "w"}
TREE_OVER = {"*": "y", "o": "r"}
HOUSE_OVER = {"[": "y", "]": "y", "n": "w"}
STAR_OVER = {"*": "y", "|": "y", "-": "y", "/": "y", "\\": "y"}


def scene_head(w=64, h=9, seed=7):
    cv = Canvas(w, h)
    ground = h - 1
    cv.stamp(STAR_BIG, 0, 3, "y", STAR_OVER)
    cv.stamp(STAR_MED, 1, 55, "y", STAR_OVER)
    place = [(TREE_L, 9, "g", TREE_OVER), (HOUSE_L, 21, "r", HOUSE_OVER), (TREE_M, 29, "g", TREE_OVER), (HOUSE_W, 36, "o", HOUSE_OVER), (TREE_L, 46, "g", TREE_OVER), (HOUSE_M, 58, "r", HOUSE_OVER)]
    for art, c, cls, over in place:
        cv.stamp(art, ground - height(art), c, cls, over)
    rnd = random.Random(seed)
    for c in range(w):
        cv.cells[ground][c] = (rnd.choice(".'.'-"), "g")
    for _ in range(14):
        r, c = rnd.randrange(0, h - 3), rnd.randrange(w)
        if cv.free(r, c):
            cv.cells[r][c] = (rnd.choice("..+*"), "y" if rnd.random() < .4 else "k")
    return cv


def scene_foot(w=360, h=7, seed=11):
    cv = Canvas(w, h)
    track = h - 1
    mid = w // 2
    train_w = max(len(l) for l in TRAIN.strip("\n").split("\n"))
    t0 = mid - train_w // 2
    cv.stamp(TRAIN, track - height(TRAIN), t0, "o", TRAIN_OVER)
    rnd = random.Random(seed)
    for c in range(w):
        cv.cells[track][c] = ("H" if c % 14 == 3 else "=", "k")
    objs = [(TREE_S, "g", TREE_OVER), (HOUSE_M, "r", HOUSE_OVER), (TREE_M, "g", TREE_OVER), (HOUSE_L, "o", HOUSE_OVER), (TREE_S, "g", TREE_OVER), (HOUSE_M, "r", HOUSE_OVER)]
    c = 2
    while c < w - 8:
        art, cls, over = rnd.choice(objs)
        aw = max(len(l) for l in art.strip("\n").split("\n"))
        if t0 - 3 < c + aw and c < t0 + train_w + 3:
            c = t0 + train_w + 3
            continue
        cv.stamp(art, track - height(art), c, cls, over)
        c += aw + rnd.randrange(3, 9)
    for _ in range(50):
        r, cc = rnd.randrange(0, h - 4), rnd.randrange(w)
        if cv.free(r, cc):
            cv.cells[r][cc] = (rnd.choice("..+*"), "y" if rnd.random() < .5 else "k")
    return cv


def starfield(w=300, h=110, seed=2026):
    rnd = random.Random(seed)
    cv = Canvas(w, h)
    for r in range(h):
        for c in range(w):
            if rnd.random() < 0.012:
                cv.cells[r][c] = (rnd.choice(".....*+"), "y" if rnd.random() < .3 else "k")
    return cv
