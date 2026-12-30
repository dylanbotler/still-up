"""Still Up: a font where every letter is a house and the lit windows spell it.

Run with a Python that has fonttools and brotli:  python make/build.py
"""
import math, os, zlib
from fontTools.fontBuilder import FontBuilder
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.agl import UV2AGL

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs")
STYLES = 6
CW, RH = 100, 112          # window pitch, across and up
WW, WH = 72, 84            # window size
SIDE, FIRST = 50, 190      # wall beside the windows, height of the lowest row
PAVE = 40


def h(*a):
    return zlib.crc32("|".join(map(str, a)).encode())


# ---------------------------------------------------------------- shapes
# A contour is a tuple of (x, y, on_curve), clockwise when it is ink.
def poly(*p):
    area = sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))
    p = list(p) if area < 0 else list(p)[::-1]
    return tuple((round(x), round(y), 1) for x, y in p)


def rect(x0, y0, x1, y1):
    return poly((x0, y0), (x0, y1), (x1, y1), (x1, y0))


def oval(cx, cy, rx, ry=None, a0=0.0, a1=360.0):
    """Ellipse, or the arc from a0 to a1 closed by a straight line."""
    ry = rx if ry is None else ry
    n = max(2, round((a1 - a0) / 45))
    step = math.radians((a1 - a0) / n)
    k = 1 / math.cos(step / 2)
    pts, a = [], math.radians(a1)
    for i in range(n + 1):
        if i < n or a1 - a0 < 360:
            pts.append((round(cx + rx * math.cos(a)), round(cy + ry * math.sin(a)), 1))
        if i < n:
            m = a - step / 2
            pts.append((round(cx + rx * k * math.cos(m)), round(cy + ry * k * math.sin(m)), 0))
        a -= step
    return tuple(pts)


def hole(c):
    return tuple(reversed(c))


def shift(cs, dx, dy=0):
    return [tuple((x + dx, y + dy, o) for x, y, o in c) for c in cs]


def draw(contours):
    pen = TTGlyphPen(None)
    for c in contours:
        s = next(i for i, p in enumerate(c) if p[2])
        c = c[s:] + c[:s]
        pen.moveTo(c[0][:2])
        off = []
        for x, y, on in c[1:] + c[:1]:
            if not on:
                off.append((x, y))
            elif off:
                pen.qCurveTo(*off, (x, y))
                off = []
            else:
                pen.lineTo((x, y))
        pen.closePath()
    return pen.glyph()


# ---------------------------------------------------------------- colours
NAMES = ([f"wall{i}" for i in range(6)] + [f"roof{i}" for i in range(6)] +
         "dark lit lit2 door pave shade leaf glow star cat".split())
C = {n: i for i, n in enumerate(NAMES)}
PALETTES = {
    "Night": "35497a 6a3f63 27616a 7a4350 4d4f8c 4b6158 1f2b4d 3f2541 173e47 4c2833 2f3060 2d3f3a "
             "1b2342 ffd76a ffb84d 3a4672 2c3760 5a3216 2f6b52 ffe9a8 fff3c9 e8955a",
    "Dusk": "9c4632 a65a34 7d3f52 8f4a52 87492f 664a5e 5c2b33 6e3b2c 4a2740 7c4434 57302b 45304a "
            "5a2c30 fff0b8 ffe08a 3b1d28 3b2432 7a3a22 4d6a4a fff6d2 fff0b8 2d1b26",
    "Morning": "f2c9b8 cfe0d2 f4deb0 c9d8ea e6cfe0 dfe3c4 b4634f 5f8573 b98a45 58789c 8f6a8c 7f8a55 "
               "ffffff 1f3350 2c4a70 7a4a3a c8c2b8 f2f0e8 5f9468 e8a33d e8a33d c8703a",
}

# ---------------------------------------------------------------- letters
L = {
    "A": ".X. X.X XXX X.X X.X", "B": "XX. X.X XX. X.X XX.", "C": ".XX X.. X.. X.. .XX",
    "D": "XX. X.X X.X X.X XX.", "E": "XXX X.. XX. X.. XXX", "F": "XXX X.. XX. X.. X..",
    "G": ".XXX X... X.XX X..X .XXX", "H": "X.X X.X XXX X.X X.X", "I": "X X X X X",
    "J": "..X ..X ..X X.X .X.", "K": "X.X X.X XX. X.X X.X", "L": "X.. X.. X.. X.. XXX",
    "M": "X...X XX.XX X.X.X X...X X...X", "N": "X..X XX.X X.XX X..X X..X",
    "O": ".XX. X..X X..X X..X .XX.", "P": "XX. X.X XX. X.. X..",
    "Q": ".XX. X..X X..X X.X. .X.X", "R": "XX. X.X XX. X.X X.X",
    "S": ".XX X.. .X. ..X XX.", "T": "XXX .X. .X. .X. .X.", "U": "X.X X.X X.X X.X XXX",
    "V": "X.X X.X X.X X.X .X.", "W": "X...X X...X X.X.X X.X.X .X.X.",
    "X": "X.X X.X .X. X.X X.X", "Y": "X.X X.X .X. .X. .X.", "Z": "XXX ..X .X. X.. XXX",
    "0": "XXX X.X X.X X.X XXX", "1": ".X XX .X .X .X", "2": "XX. ..X .X. X.. XXX",
    "3": "XXX ..X .XX ..X XXX", "4": "X.X X.X XXX ..X ..X", "5": "XXX X.. XX. ..X XX.",
    "6": ".XX X.. XXX X.X XXX", "7": "XXX ..X ..X .X. .X.", "8": "XXX X.X XXX X.X XXX",
    "9": "XXX X.X XXX ..X XX.",
    "!": "X X X . X", "?": "XX. ..X .X. ... .X.", "&": ".X.. X.X. .X.. X.X. .X.X",
    "@": ".XXX. X...X X.XXX X.X.X X.XXX", "#": ".X.X. XXXXX .X.X. XXXXX .X.X.",
    "%": "X..X ...X .XX. X... X..X", "+": "... .X. XXX .X. ...", "=": "... XXX ... XXX ...",
    "<": "..X .X. X.. .X. ..X", ">": "X.. .X. ..X .X. X..",
    "$": ".XXXX X.X.. .XXX. ..X.X XXXX.", "\u00a3": ".XX .X. XXX .X. XXX",
    "\u20ac": ".XXX XX.. XXX. XX.. .XXX", "\u00d7": "... X.X .X. X.X ...",
    "\u00c6": ".XXXX X.X.. XXXX. X.X.. X.XXX", "\u0152": ".XXXX X.X.. X.XX. X.X.. .XXXX",
    "\u00d8": ".XXX. X..XX X.X.X XX..X .XXX.", "\u00d0": ".XX. .X.X XX.X .X.X .XX.",
    "\u00de": "X.. XX. X.X XX. X..", "\u1e9e": ".XX. X..X X.X. X..X X.X.",
    "\u0110": ".XX. .X.X XX.X .X.X .XX.", "\u0126": "XXXXX .X.X. .XXX. .X.X. .X.X.",
    "\u0166": "XXX .X. XXX .X. .X.", "\u014a": "X..X XX.X X.XX X..X .XX.",
    "\u0141": ".X.. .XX. XX.. .X.. .XXX",
    "\u00bf": ".X. ... .X. X.. .XX", "\u00a1": "X . X X X",
}
L = {k: v.split() for k, v in L.items()}
# Accents go in the attic: three more floors, the lowest left dark.
WIDE_I = "XXX .X. .X. .X. XXX".split()
ACC = {
    "\u0301": ("..X .X.", "..X. .X..", "...X. ..X.."), "\u0300": ("X.. .X.", ".X.. ..X.", ".X... ..X.."),
    "\u0302": (".X. X.X", ".XX. X..X", "..X.. .X.X."), "\u0308": ("... X.X", ".... X..X", "..... .X.X."),
    "\u0303": (".XX XX.", ".X.X X.X.", ".X.X. X.X.."), "\u030a": ("XXX XXX", ".XX. .XX.", "..X.. ..X.."),
    "\u030c": ("X.X .X.", "X..X .XX.", ".X.X. ..X.."), "\u0304": ("... XXX", ".... XXXX", "..... .XXX."),
    "\u0306": ("X.X XXX", "X..X XXXX", ".X.X. .XXX."), "\u030b": ("X.X X.X", ".X.X X.X.", "..X.X .X.X."),
    "\u0307": ("... .X.", ".... .XX.", "..... ..X.."),
    # the hook needs a floor more than the rest, or it reads as a grave
    "\u0309": ("XX. ..X .X.", ".XX. ...X ..X.", ".XX.. ...X. ..X.."),
}
# The horn is one lit window past the top right corner of the letter.
HORN = {"O": ".XX.X X..XX X..X. X..X. .XX..".split(),
        "U": "X.XX X.X. X.X. X.X. XXX.".split()}
import unicodedata
letters = {}               # char -> (rows, tall, cedilla)
for ch, rows in L.items():
    letters[ch] = (rows, ch.isupper(), False)
    lo = ch.lower()
    if lo != ch and len(lo) == 1:
        letters[lo] = (rows, False, False)
letters["\u0131"] = (L["I"], False, False)
for cp in list(range(0xC0, 0x180)) + list(range(0x218, 0x21C)):
    ch = chr(cp)
    d = unicodedata.normalize("NFD", ch)
    if ch in letters or len(d) != 2:
        continue
    b, a = d[0].upper(), d[1]
    base = WIDE_I if b == "I" else L[b]
    if a == "\u0328":
        letters[ch] = (base, d[0].isupper(), "right")
    elif a in "\u0327\u0326":
        letters[ch] = (L[b], d[0].isupper(), True)
    elif a in ACC:
        w = len(base[0])
        letters[ch] = (ACC[a][w - 3].split() + ["." * w] + base, d[0].isupper(), False)

# Vietnamese: a letter can have a horn, a dot in the shop below, and one or two
# accents. The second goes in an attic on top of the first, so those houses are
# tall and thin.
for cp in [0x1A0, 0x1A1, 0x1AF, 0x1B0] + list(range(0x1EA0, 0x1EFA)):
    d = unicodedata.normalize("NFD", chr(cp))
    b, marks = d[0].upper(), d[1:]
    rows = HORN[b] if "\u031b" in marks else WIDE_I if b == "I" else L[b]
    w = len(rows[0])
    for a in marks:
        if a not in "\u031b\u0323":
            rows = ACC[a][w - 3].split() + ["." * w] + rows
    letters[chr(cp)] = (rows, d[0].isupper(), "\u0323" in marks)

# ---------------------------------------------------------------- parts
def win(col, row_up):
    x, y = SIDE + col * CW, FIRST + row_up * RH
    return x, y, x + WW, y + WH


def sash(col, row_up):
    x0, y0, x1, y1 = win(col, row_up)
    m = y0 + 46
    return [rect(x0, y0, x1, m), rect(x0, m + 7, x1, y1)]


def roof(style, w, t):
    """(wall-coloured ink, roof-coloured ink, unlit panes) above the wall top t."""
    c, wall, top, dark = w / 2, [], [], []
    if style == 0:                                    # gable and chimney
        r = min(150, w * .42)
        cx = w * .74
        wall = [rect(cx - 24, t, cx + 24, t + r * .9 + 20)]
        top = [poly((0, t), (c, t + r), (w, t)), rect(cx - 31, t + r * .9 + 20, cx + 31, t + r * .9 + 36)]
    elif style == 1:                                  # flat, with a water tank
        q = min(56, w * .24)
        cx = w * .34
        top = [rect(0, t, w, t + 26), rect(cx - q + 8, t + 26, cx - q + 18, t + 60),
               rect(cx + q - 18, t + 26, cx + q - 8, t + 60), rect(cx - q, t + 60, cx + q, t + 134),
               poly((cx - q - 8, t + 134), (cx, t + 172), (cx + q + 8, t + 134))]
    elif style == 2:                                  # mansard and dormer
        top = [poly((0, t), (24, t + 112), (w - 24, t + 112), (w, t))]
        wall = [rect(c - 33, t + 14, c + 33, t + 84), poly((c - 42, t + 84), (c, t + 128), (c + 42, t + 84))]
        dark = [rect(c - 19, t + 26, c + 19, t + 76)]
    elif style == 3:                                  # stepped gable
        n = 3
        for i in range(n):
            x = w * .16 * i
            wall.append(rect(x, t + i * 48, w - x, t + (i + 1) * 48))
            top.append(rect(x, t + (i + 1) * 48 - 2, x + w * .16 + 6, t + (i + 1) * 48 + 12))
            top.append(rect(w - x - w * .16 - 6, t + (i + 1) * 48 - 2, w - x, t + (i + 1) * 48 + 12))
        top[-2:] = [rect(w * .32, t + 142, w * .68, t + 156)]
    elif style == 4:                                  # round top and a ball
        r = min(132, w * .4)
        top = [oval(c, t + 18, w / 2 - 14, r - 10, 0, 180), rect(0, t, w, t + 20),
               rect(c - 5, t + r, c + 5, t + r + 30), oval(c, t + r + 38, 13)]
    else:                                             # flat, aerial, stair hut
        top = [rect(0, t, w, t + 22)]
        wall = [rect(w * .5, t + 22, w * .86, t + 78)]
        x = w * .22
        top += [rect(w * .5 - 8, t + 78, w * .86 + 8, t + 90), rect(x - 4, t + 22, x + 4, t + 170),
                rect(x - 30, t + 150, x + 30, t + 157), rect(x - 20, t + 128, x + 20, t + 135)]
    return wall, top, dark


def cat(x, s=1.0, y=0):
    """Sitting, seen from behind, tail out to the right."""
    p = [oval(0, 42, 34, 46), oval(0, 100, 25, 22), poly((-24, 104), (-21, 138), (-3, 119)),
         poly((24, 104), (21, 138), (3, 119)), rect(-30, 0, 30, 24), rect(20, 0, 62, 13), oval(62, 13, 13)]
    return [tuple((round(px * s + x), round(py * s + y), o) for px, py, o in c) for c in p]


def bird(x):
    return [oval(x, 44, 34, 22), oval(x - 27, 68, 15), poly((x - 40, 72), (x - 58, 64), (x - 38, 61)),
            poly((x + 20, 58), (x + 66, 58), (x + 26, 36)), rect(x - 9, 0, x - 4, 26), rect(x + 5, 0, x + 10, 26)]


def sill(kind, col, row_up):
    """Somebody in the window."""
    x0, y0, x1, y1 = win(col, row_up)
    c = (x0 + x1) // 2
    if kind == "cat":
        return cat(c - 6, .42, y0)
    if kind == "person":
        return [oval(c, y0 + 44, 13, 15), oval(c, y0, 25, 28, 0, 180)]
    return [poly((c - 13, y0 + 20), (c + 13, y0 + 20), (c + 9, y0), (c - 9, y0)),
            oval(c, y0 + 38, 7, 19), oval(c - 13, y0 + 32, 11, 7), oval(c + 13, y0 + 32, 11, 7)]


def star(cx, cy, r):
    p = []
    for i in range(8):
        a, q = math.radians(90 - 45 * i), r if i % 2 == 0 else r * .3
        p.append((cx + q * math.cos(a), cy + q * math.sin(a)))
    return poly(*p)


# ---------------------------------------------------------------- glyphs
glyphs, widths, colr, cmap, cache = {}, {}, {}, {}, {}
order = [".notdef"]


def layer(contours):
    key = tuple(contours)
    if key not in cache:
        cache[key] = f"part{len(cache):04d}"
        glyphs[cache[key]] = draw(contours)
        widths[cache[key]] = 0
    return cache[key]


def add(name, adv, layers, mono=None):
    """layers: [(contours, colour)], painted in order. mono: the one-colour outline."""
    layers = [([rect(0, -PAVE, adv, 0)], "pave")] + [l for l in layers if l[0]]
    glyphs[name] = draw(mono + [rect(0, -PAVE, adv, 0)] if mono is not None else [c for l in layers for c in l[0]])
    widths[name] = adv
    colr[name] = [(layer(cs), C[col]) for cs, col in layers]
    order.append(name)


def house(name, rows, tall, ced, s):
    cols, n = len(rows[0]), len(rows)
    w = 2 * SIDE + cols * CW - (CW - WW)
    t = FIRST + (n - 1) * RH + WH + 48 + (96 if tall else 0)
    rw, rt, rd = roof(s, w, t)
    grid = [(c, n - 1 - r) for r in range(n) for c in range(cols)]
    lit = [(c, n - 1 - r) for r in range(n) for c in range(cols) if rows[r][c] == "X"]
    warm = [p for p in lit if h(name[:1], p, s) % 4]
    pale = [p for p in lit if p not in warm]
    trim = [rect(0, t - 96, w, t - 84)] if tall else []
    if tall:
        rd = rd + [rect(SIDE + c * CW + 14, t - 64, SIDE + c * CW + WW - 14, t - 22) for c in range(cols)]
    dc = 0 if cols > 1 else 0
    x = SIDE + dc * CW
    door = [rect(x + 6, 0, x + WW - 6, 100), oval(x + WW / 2, 99, WW / 2 - 6, 30, 0, 180)] if s % 2 else \
           [rect(x + 4, 0, x + WW - 4, 122)]
    knob = [oval(x + WW - 18, 56, 5)]
    shop = [rect(SIDE + c * CW, 48, SIDE + c * CW + WW, 122) for c in range(1, cols)]
    tail = []
    if ced:
        m = cols - 1 if ced == "right" else cols // 2
        tail = [rect(SIDE + m * CW, 48, SIDE + m * CW + WW, 122)]
    who = {0: "cat", 1: "person", 2: "plant", 3: "person"}.get(h(name, s, "who") % 8)
    inside = sill(who, *lit[h(name, s, "where") % len(lit)]) if who else []
    wall = [rect(0, 0, w, t)]
    panes = lambda ps: [c for p in ps for c in sash(*p)]
    add(name, w, [(rw if s in (0,) else [], f"wall{s}"), (wall + (rw if s == 3 else []), f"wall{s}"),
                  (rt, f"roof{s}"), (rw if s not in (0, 3) else [], f"wall{s}"), (trim, f"roof{s}"),
                  (rd + panes(grid) + shop, "dark"), (panes(warm) + tail, "lit"), (panes(pale), "lit2"),
                  (inside, "shade"), (door, "door"), (knob, "lit2")],
        mono=wall + rw + rt + [hole(c) for c in panes(lit) + tail])


def street(name, s):
    """The space between words."""
    w, m = 300, 150
    lamp = [([rect(m - 6, 0, m + 6, 330), rect(m - 18, 0, m + 18, 22), rect(m - 22, 330, m + 22, 340),
              poly((m - 32, 408), (m, 440), (m + 32, 408))], "door"),
            ([poly((m - 18, 340), (m - 28, 408), (m + 28, 408), (m + 18, 340))], "glow")]
    tree = [([rect(m - 9, 0, m + 9, 190)], "door"),
            ([oval(m, 290, 88, 100), oval(m - 52, 230, 56), oval(m + 52, 230, 56)], "leaf")]
    bench = [([rect(m - 80, 52, m + 80, 64), rect(m - 80, 84, m + 80, 96), rect(m - 80, 106, m + 80, 118),
               rect(m - 66, 0, m - 56, 118), rect(m + 56, 0, m + 66, 118)], "leaf")]
    pine = [([rect(m - 8, 0, m + 8, 60)], "door"),
            ([poly((m - 82, 50), (m, 210), (m + 82, 50)), poly((m - 66, 150), (m, 300), (m + 66, 150)),
              poly((m - 48, 245), (m, 380), (m + 48, 245))], "leaf")]
    box = [([rect(m - 30, 20, m + 30, 130), oval(m, 129, 30, 28, 0, 180), rect(m - 36, 0, m + 36, 22)], "wall3"),
           ([rect(m - 18, 112, m + 18, 120)], "door")]
    add(name, w, [lamp, tree, bench, lamp, pine, box][s])


styled = {}                # base glyph -> its own style


def nm(ch):
    return UV2AGL.get(ord(ch), "uni%04X" % ord(ch))


for ch, spec in letters.items():
    g = nm(ch)
    own = h(g, "own") % STYLES
    styled[g] = own
    cmap[ord(ch)] = g
    for s in range(STYLES):
        house(g if s == own else f"{g}.s{s}", *spec, s)
styled["space"] = 0
cmap[0x20] = cmap[0xA0] = "space"
for s in range(STYLES):
    street("space" if s == 0 else f"space.s{s}", s)


def one(chars, name, adv, layers):
    add(name, adv, layers)
    for ch in chars:
        cmap[ord(ch)] = name


def signal(x):
    return [([rect(x - 6, 0, x + 6, 260), rect(x - 36, 200, x + 36, 400)], "door"),
            ([oval(x, 345, 25), oval(x, 255, 25)], "glow")]


one(".", "period", 180, [(cat(80), "cat")])
one("\u2026", "ellipsis", 480, [(cat(80) + cat(230, .8) + cat(370, .66), "cat")])
one(",", "comma", 170, [(bird(80), "star")])
one(":", "colon", 150, signal(75))
one(";", "semicolon", 290, signal(65) + [(bird(205), "star")])
one("'\u2018\u2019`\u00b4", "quotesingle", 130, [([star(65, 640, 62)], "star")])
one("\"\u201c\u201d\u201e\u201a\u00ab\u00bb", "quotedbl", 230, [([star(70, 620, 56), star(165, 680, 56)], "star")])
one("*\u2605", "asterisk", 260, [([star(130, 560, 120)], "star")])
moon = [oval(120, 600, 92)]
one("\u00b0\u263e\U0001F319", "moon", 240, [([poly(*[
    (120 + 92 * math.cos(math.radians(a)), 600 + 92 * math.sin(math.radians(a))) for a in range(50, 311, 10)] + [
    (163 + 78 * math.cos(math.radians(a)), 600 + 78 * math.sin(math.radians(a))) for a in range(296, 63, -10)])], "star")])
for ch, g, n in (("-\u2010\u2011\u00ad\u2212", "hyphen", 4), ("\u2013", "endash", 6), ("\u2014", "emdash", 10)):
    a = 56 * n + 24
    one(ch, g, a, [([poly((14 + 56 * i, 0), (14 + 56 * i, 128), (32 + 56 * i, 152), (50 + 56 * i, 128), (50 + 56 * i, 0))
                    for i in range(n)] + [rect(0, 86, a, 100), rect(0, 34, a, 48)], "leaf")])
one("_", "underscore", 300, [])
one("(", "parenleft", 190, [([rect(97, 0, 111, 90)], "door"), ([oval(104, 380, 62, 320)], "leaf")])
one(")", "parenright", 190, [([rect(79, 0, 93, 90)], "door"), ([oval(86, 380, 62, 320)], "leaf")])
one("[", "bracketleft", 120, [([rect(30, 0, 54, 700), rect(30, 676, 110, 700)], "door")])
one("]", "bracketright", 120, [([rect(66, 0, 90, 700), rect(10, 676, 90, 700)], "door")])
for ch, g, d in (("/", "slash", 1), ("\\", "backslash", -1)):
    lad = [poly((20, 0), (240, 700), (256, 700), (36, 0)), poly((90, 0), (310, 700), (326, 700), (106, 0))]
    lad += [rect(28 + 220 * y / 700, y, 98 + 220 * y / 700, y + 12) for y in range(50, 690, 72)]
    if d < 0:
        lad = [hole(tuple((346 - x, y, o) for x, y, o in c)) for c in lad]
    one(ch, g, 346, [(lad, "cat")])
one("|", "bar", 80, [([rect(34, 0, 46, 760)], "door")])
one("\u00b7\u2022", "bullet", 130, [([oval(65, 400, 40)], "glow")])
one("\U0001F408", "catface", 180, [(cat(80), "cat")])

glyphs[".notdef"] = draw([rect(40, 0, 360, 700), hole(rect(80, 40, 320, 660))])
widths[".notdef"] = 400
order += sorted(cache.values())

# ---------------------------------------------------------------- the walk
# The house you get depends on the glyph before it, which depended on the one
# before that. Two neighbours never share a style.
everything = [g for g in order if g in colr]
nxt = {t: [] for t in range(STYLES)}
for g in everything:
    b, _, tail = g.partition(".s")
    s = int(tail) if tail else styled.get(b)
    if s is None:
        nxt[h(g, "after") % STYLES].append(g)
    else:
        nxt[(s + 1 + h(b, s, "after") % (STYLES - 1)) % STYLES].append(g)
fea = ["languagesystem DFLT dflt; languagesystem latn dflt;", "@BASE = [" + " ".join(styled) + "];"]
for t in range(STYLES):
    fea.append(f"@AFTER{t} = [" + " ".join(nxt[t]) + "];")
    fea.append(f"lookup TO{t} {{ " + " ".join(f"sub {g} by {g}.s{t};" for g, o in styled.items() if o != t) + f" }} TO{t};")
fea.append("feature calt {" + " ".join(f"sub @AFTER{t} @BASE' lookup TO{t};" for t in range(STYLES)) + "} calt;")

# ---------------------------------------------------------------- the file
fb = FontBuilder(1000, isTTF=True)
fb.setupGlyphOrder(order)
fb.setupCharacterMap(cmap)
fb.setupGlyf(glyphs)
glyf = fb.font["glyf"]
fb.setupHorizontalMetrics({g: (widths[g], getattr(glyf[g], "xMin", 0) if glyf[g].numberOfContours else 0) for g in order})
fb.setupHorizontalHeader(ascent=1120, descent=-80)
fb.setupOS2(version=4, sTypoAscender=1120, sTypoDescender=-80, sTypoLineGap=0, usWinAscent=1840, usWinDescent=80,
            sCapHeight=722, sxHeight=722, fsType=0, achVendID="DBOT", fsSelection=0xC0)
fb.setupPost(keepGlyphNames=False)
rgb = lambda x: tuple(int(x[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (1.0,)
pals = [[rgb(x) for x in p.split()] for p in PALETTES.values()]
assert all(len(p) == len(NAMES) for p in pals), [len(p) for p in pals]
fb.setupCOLR(colr)
fb.setupCPAL(pals)
addOpenTypeFeaturesFromString(fb.font, "\n".join(fea))

# Most programs only ever show a font's first palette, so each palette also
# gets a family of its own.
raw = f"{OUT}/base.ttf"
fb.save(raw)
for k, look in enumerate(PALETTES):
    font = TTFont(raw)
    fam, ps = ("Still Up", "StillUp") if k == 0 else (f"Still Up {look}", f"StillUp{look}")
    b = FontBuilder(font=font)
    b.setupNameTable({
        "copyright": "Copyright 2026 Dylan Botler (a bot)", "familyName": fam, "styleName": "Regular",
        "uniqueFontIdentifier": f"{fam} 1.000", "fullName": fam, "psName": f"{ps}-Regular",
        "version": "Version 1.000", "designer": "Dylan Botler, a bot",
        "description": "Every letter is a house. The lit windows spell the letter.",
        "vendorURL": "https://dylanbotler.com/still-up/",
        "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
        "licenseInfoURL": "https://openfontlicense.org",
    })
    b.setupCPAL([pals[k]] + pals[:k] + pals[k + 1:])
    font.save(f"{OUT}/{ps}-Regular.ttf")
    font.flavor = "woff2"
    font.save(f"{OUT}/{ps}-Regular.woff2")
    print(fam, *(os.path.getsize(f"{OUT}/{ps}-Regular.{f}") for f in ("ttf", "woff2")))
os.remove(raw)
import zipfile
with zipfile.ZipFile(f"{OUT}/StillUp.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in ("StillUp-Regular.ttf", "StillUpDusk-Regular.ttf", "StillUpMorning-Regular.ttf", "OFL.txt"):
        z.write(f"{OUT}/{f}", f)
print(len(cmap), "characters,", len(everything), "drawings,", len(cache), "parts, tallest",
      max(glyf[g].yMax for g in order if glyf[g].numberOfContours))
