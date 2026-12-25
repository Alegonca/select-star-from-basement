"""Basement Box: the lines, blocks and signs the game prints that VT323 does not have, drawn here on VT323's cell."""
import sys
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
v = TTFont(sys.argv[1]); upm = v["head"].unitsPerEm; asc, desc = v["hhea"].ascent, v["hhea"].descent; adv = v["hmtx"]["A"][0]
print("cell", upm, asc, desc, adv)
W, H = 8, 16
px, py = adv / W, (asc - desc) / H
L, M, D1, D2 = 3, 7, 2, 5                      # thin line: columns 3-4, rows 7-8; double: 2 and 5
def cell(): return [[0] * W for _ in range(H)]
def rect(c, x0, y0, x1, y1):
    for y in range(y0, y1):
        for x in range(x0, x1): c[y][x] = 1
def thin(n=0, s=0, w=0, e=0):
    c = cell()
    if n: rect(c, 3, 0, 5, 9)
    if s: rect(c, 3, 7, 5, 16)
    if w: rect(c, 0, 7, 5, 8)
    if e: rect(c, 3, 7, 8, 8)
    return c
def raw(*rects):
    c = cell()
    for r in rects: rect(c, *r)
    return c
def art(rows, top=4):
    c = cell()
    for i, r in enumerate(rows):
        for x, ch in enumerate(r): c[top + i][x] = ch == "#"
    return c
def shade(f): return [[int(f(x, y)) for x in range(W)] for y in range(H)]
G = {
 "─": thin(w=1, e=1), "│": thin(n=1, s=1), "┌": thin(s=1, e=1), "┐": thin(s=1, w=1), "└": thin(n=1, e=1), "┘": thin(n=1, w=1),
 "├": thin(n=1, s=1, e=1), "┤": thin(n=1, s=1, w=1), "┬": thin(s=1, w=1, e=1), "┴": thin(n=1, w=1, e=1), "┼": thin(1, 1, 1, 1),
 "═": raw((0, 6, 8, 7), (0, 9, 8, 10)), "║": raw((2, 0, 3, 16), (5, 0, 6, 16)),
 "╔": raw((2, 6, 8, 7), (2, 6, 3, 16), (5, 9, 8, 10), (5, 9, 6, 16)), "╗": raw((0, 6, 6, 7), (5, 6, 6, 16), (0, 9, 3, 10), (2, 9, 3, 16)),
 "╚": raw((2, 0, 3, 10), (2, 9, 8, 10), (5, 0, 6, 7), (5, 6, 8, 7)), "╝": raw((5, 0, 6, 10), (0, 9, 6, 10), (2, 0, 3, 7), (0, 6, 3, 7)),
 "╡": raw((3, 0, 5, 16), (0, 6, 5, 7), (0, 9, 5, 10)), "╧": raw((0, 6, 8, 7), (0, 9, 8, 10), (3, 0, 5, 7)),
 "▀": raw((0, 0, 8, 8)), "▄": raw((0, 8, 8, 16)), "█": raw((0, 0, 8, 16)),
 "░": shade(lambda x, y: (x + 2 * (y % 2)) % 4 == 0), "▒": shade(lambda x, y: (x + y) % 2 == 0), "▓": shade(lambda x, y: (x + 2 * (y % 2)) % 4 != 0),
 "■": raw((1, 5, 7, 11)), "□": art(["######..", "#....#..", "#....#..", "#....#..", "#....#..", "######.."], 5), "▰": art(["..######", "..######", ".######.", ".######.", "######..", "######.."], 5),
 "▲": art(["...##...", "...##...", "..####..", "..####..", ".######.", ".######.", "########"], 4), "►": art(["##......", "####....", "######..", "########", "######..", "####....", "##......"], 5),
 "◄": art(["......##", "....####", "..######", "########", "..######", "....####", "......##"], 5), "◆": art(["...##...", "..####..", ".######.", "########", ".######.", "..####..", "...##..."], 5),
 "◉": art(["..####..", ".#....#.", "#..##..#", "#.####.#", "#..##..#", ".#....#.", "..####.."], 5), "○": art(["..####..", ".#....#.", "#......#", "#......#", "#......#", ".#....#.", "..####.."], 5),
 "★": art(["...##...", "...##...", "########", ".######.", "..####..", ".##..##.", ".#....#."], 4), "☆": art(["...##...", "..#..#..", "###..###", ".#....#.", "..#..#..", ".#.##.#.", ".##..##."], 4),
 "✔": art([".......#", "......##", ".....##.", "#...##..", "##.##...", ".###....", "..#....."], 4), "✘": art(["##...##.", ".##.##..", "..###...", "..###...", ".##.##..", "##...##."], 5),
 "✱": art(["...#....", ".#.#.#..", "..###...", "#######.", "..###...", ".#.#.#..", "...#...."], 4),
 "↑": art(["...##...", "..####..", ".######.", "...##...", "...##...", "...##...", "...##...", "...##..."], 4), "↓": art(["...##...", "...##...", "...##...", "...##...", "...##...", ".######.", "..####..", "...##..."], 4),
}
glyphs, cmap, metrics = {}, {}, {}
def draw(c, line=False):
    pen = TTGlyphPen(None)
    if c:
        for y in range(H):
            x = 0
            while x < W:
                if not c[y][x]: x += 1; continue
                e = x
                while e < W and c[y][e]: e += 1
                x0, x1, y1, y0 = round(x * px), round(e * px), round(asc - y * py), round(asc - (y + 1) * py)
                if line:                     # lines run a hair past the cell, so that they join up
                    x0 -= 12 * (x == 0); x1 += 12 * (e == W); y1 += 12 * (y == 0); y0 -= 12 * (y == H - 1)
                pen.moveTo((x0, y0)); pen.lineTo((x0, y1)); pen.lineTo((x1, y1)); pen.lineTo((x1, y0)); pen.closePath(); x = e
    return pen.glyph()
for name, c in [(".notdef", None), *((f"uni{ord(k):04X}", c) for k, c in G.items())]:
    glyphs[name] = g = draw(c, name[3:].startswith("25") and int(name[3:], 16) < 0x2580 if c else False)
    if c: g.recalcBounds(None)
    metrics[name] = (adv, g.xMin if c else 0)
    if name != ".notdef": cmap[int(name[3:], 16)] = name
fb = FontBuilder(upm, isTTF=True); fb.setupGlyphOrder(list(glyphs)); fb.setupCharacterMap(cmap); fb.setupGlyf(glyphs); fb.setupHorizontalMetrics(metrics)
fb.setupHorizontalHeader(ascent=asc, descent=desc); fb.setupNameTable({"familyName": "Basement Box", "styleName": "Regular"}); fb.setupOS2(sTypoAscender=asc, sTypoDescender=desc, usWinAscent=asc, usWinDescent=-desc); fb.setupPost()
fb.font.flavor = "woff2"; fb.save(sys.argv[2])
