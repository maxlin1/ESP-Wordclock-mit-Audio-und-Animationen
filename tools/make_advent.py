"""Generate data/animations/ani_ADVENT1..4.json: an advent arrangement in two
rows - two candles at the back, two slightly offset in front, each row
standing in fir branches - with 1 ... 4 candles burning and flickering.

Usage: python3 tools/make_advent.py data/animations
"""
import json, os, random, sys

ROWS, COLS = 10, 11
BLACK = "#000000"
# (first column, top row of the wax, row of the fir branches), in the order
# they are lit: left to right, back and front alternating
CANDLES = [(1, 2, 4), (3, 7, 9), (6, 2, 4), (8, 7, 9)]
WAX_TOP, WAX_LIGHT, WAX_DARK = "#900000", "#D00000", "#A00000"
WICK = "#202020"
GREENS = ["#0B5A1A", "#13802A", "#0E6B21", "#1A9632", "#0A4A16"]
BERRY = "#E00010"
FRAMES = 12
DELAYS = [140, 170, 150, 190, 160, 130, 180, 150, 170, 140, 160, 190]


def hexc(r, g, b):
    return "#%02X%02X%02X" % tuple(max(0, min(255, int(v))) for v in (r, g, b))


def branches(g, row, first, last, berries):
    for c in range(first, last + 1):
        g[row][c] = GREENS[(c * 3 + row) % len(GREENS)]
    for c in berries:
        g[row][c] = BERRY


def frame(lit, rnd):
    g = [[BLACK] * COLS for _ in range(ROWS)]
    # back row first, the front row is drawn over it
    branches(g, 4, 0, 9, (5,))
    branches(g, 9, 1, 10, (2, 7))
    for i, (col, top, base) in enumerate(CANDLES):
        for r in range(top, base):
            g[r][col] = WAX_LIGHT if r > top else WAX_TOP
            g[r][col + 1] = WAX_DARK if r > top else WAX_TOP
        core = top - 1
        if i >= lit:
            g[core][col] = WICK
            continue
        f = rnd.uniform(0.75, 1.0)
        g[top][col] = hexc(230, 70 * f, 0)       # wax glows under the flame
        g[top][col + 1] = hexc(190, 45 * f, 0)
        g[core][col] = hexc(255 * f, 210 * f, 60 * f)
        g[core][col + 1] = hexc(255 * f, 185 * f, 40 * f)
        t = rnd.uniform(0.5, 1.0)
        tip = col + rnd.choice([0, 1])
        other = col + 1 if tip == col else col
        g[core - 1][tip] = hexc(255 * t, 130 * t, 0)
        g[core - 1][other] = hexc(80 * t, 35 * t, 0)
    return g


def make(lit):
    rnd = random.Random(3000 + lit)
    data = {"Name": f"ADVENT{lit}", "Loops": 5, "Laufmode": 0, "Palette": 10}
    for i in range(FRAMES):
        g = frame(lit, rnd)
        fr = {"Delay": DELAYS[i]}
        for r in range(ROWS):
            fr[f"Zeile_{r}"] = g[r]
        data[f"Frame_{i}"] = fr
    return data


out = sys.argv[1] if len(sys.argv) > 1 else "data/animations"
for n in range(1, 5):
    with open(os.path.join(out, f"ani_ADVENT{n}.json"), "w") as f:
        json.dump(make(n), f, indent=1)
