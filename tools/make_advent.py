"""Generate data/animations/ani_ADVENT1..4.json: an advent wreath with 1-4 flickering candles.

Usage: python3 tools/make_advent.py data/animations
"""
import json, random, sys, os

ROWS, COLS = 10, 11
BLACK = "#000000"
CANDLES = [1, 4, 6, 9]          # columns, lit from left to right
BODY = ["#9E0000", "#C40000", "#C40000"]  # rows 5..7 (top a bit darker)
WICK = "#1A1A1A"
FRAMES, DELAYS = 12, [140, 170, 150, 190, 160, 130, 180, 150, 170, 140, 160, 190]

def hexc(r, g, b):
    return "#%02X%02X%02X" % (max(0, min(255, int(r))), max(0, min(255, int(g))), max(0, min(255, int(b))))

def wreath(grid, rnd):
    # row 7: sprigs between the candles
    for c, col in [(0, "#0A4A16"), (2, "#11621F"), (3, "#0A4A16"), (5, "#0E5A1C"),
                   (7, "#0A4A16"), (8, "#11621F"), (10, "#0A4A16")]:
        grid[7][c] = col
    # row 8: full green band with berries
    greens = ["#0F6B22", "#178A2C", "#0C5A1C", "#1A9A32"]
    for c in range(COLS):
        grid[8][c] = greens[(c * 3) % 4]
    for c in (2, 5, 8):
        grid[8][c] = "#E00010"
    # row 9: lower, darker edge of the wreath
    for c in range(1, 10):
        grid[9][c] = ["#0A4A16", "#0E5A1C"][c % 2]
    grid[9][4] = "#B0000C"

def frame(lit, rnd):
    g = [[BLACK] * COLS for _ in range(ROWS)]
    wreath(g, rnd)
    for i, c in enumerate(CANDLES):
        for k, r in enumerate((5, 6, 7)):
            g[r][c] = BODY[k]
        if i >= lit:
            g[4][c] = WICK
            continue
        # flame: bright core in row 4, flickering tip in row 3, sometimes a
        # faint tongue in row 2, a little sway to the sides
        f = rnd.uniform(0.75, 1.0)
        g[4][c] = hexc(255 * f, 200 * f, 40 * f)
        t = rnd.uniform(0.45, 1.0)
        sway = rnd.choice([0, 0, 0, -1, 1])
        tip = c + sway if 0 <= c + sway < COLS else c
        g[3][tip] = hexc(255 * t, 120 * t, 0)
        if tip != c:
            g[3][c] = hexc(90 * t, 40 * t, 0)
        if rnd.random() < 0.35:
            g[2][tip] = hexc(70, 30, 0)
        # warm glow next to the flame
        for dc in (-1, 1):
            cc = c + dc
            if 0 <= cc < COLS and g[4][cc] == BLACK:
                g[4][cc] = hexc(40 * f, 20 * f, 0)
    return g

def make(lit):
    rnd = random.Random(1000 + lit)
    data = {"Name": f"ADVENT{lit}", "Loops": 5, "Laufmode": 0, "Palette": 10}
    for i in range(FRAMES):
        g = frame(lit, rnd)
        fr = {"Delay": DELAYS[i]}
        for r in range(ROWS):
            fr[f"Zeile_{r}"] = g[r]
        data[f"Frame_{i}"] = fr
    return data

out = sys.argv[1]
for n in range(1, 5):
    with open(os.path.join(out, f"ani_ADVENT{n}.json"), "w") as f:
        json.dump(make(n), f, indent=1)
