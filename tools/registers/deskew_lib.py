"""deskew_lib.py: columns(fn, t_line, numcol) -> (skew in degrees, gutter x, left column's lines, right column's lines)
for a two-column hOCR page (MDZ): find the skew (the angle whose projection of the word centres onto the vertical is
sharpest), rotate the word centres by it, split at the gutter (the middle of the widest run of x's that the fewest word
boxes cross, between 30% and 70% of the text width; with numcol, for a register whose page numbers stand right-aligned
at each column's end, just right of the left column's numbers) and group each column's words into lines (t_line: the
largest gap between a line's mean height and a word's, in median word heights)."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from regpaths import WORK, REPO
import re, html, math, statistics, collections
def words_of(fn):
    t = open(fn, encoding='utf-8', errors='replace').read(); W = []
    for m in re.finditer(r"<span[^>]*class=['\"]ocrx_word['\"][^>]*title=['\"][^'\"]*bbox (\d+) (\d+) (\d+) (\d+)[^'\"]*['\"][^>]*>(.*?)</span>", t, re.S):
        x0, y0, x1, y1 = map(int, m.groups()[:4]); w = html.unescape(re.sub(r'<[^>]+>', '', m.group(5))).strip()
        if w: W.append((x0, y0, x1, y1, w))
    return W
def skew(W, hmed):
    best = (0, 0.0)
    for i in range(-40, 41):
        a = math.radians(i / 10); t = math.tan(a)
        bins = {}
        for x0, y0, x1, y1, w in W:
            xc, yc = (x0 + x1) / 2, (y0 + y1) / 2
            b = int((yc - xc * t) / (hmed / 3)); bins[b] = bins.get(b, 0) + 1
        s = sum(v * v for v in bins.values())
        if s > best[0]: best = (s, t)
    return best[1]
def lines(words, hmed, t_line):
    words = sorted(words, key=lambda w: w[1]); out = []
    for wd in words:
        if out and abs(out[-1][0] - wd[1]) < t_line * hmed:
            out[-1][1].append(wd); out[-1][0] = sum(x[1] for x in out[-1][1]) / len(out[-1][1])
        else: out.append([wd[1], [wd]])
    return [' '.join(w[2] for w in sorted(ws, key=lambda w: w[0])) for y, ws in out]
def geometry(fn, numcol=False):
    """(W, hmed, tan of the skew, gutter, rotated words R = (x', y', word, x0', x1'))"""
    W = words_of(fn)
    if not W: return W, 0, 0.0, 0, []
    hmed = statistics.median(y1 - y0 for x0, y0, x1, y1, w in W)
    t = skew(W, hmed)
    R = []
    for x0, y0, x1, y1, w in W:
        xc, yc = (x0 + x1) / 2, (y0 + y1) / 2
        R.append((xc + yc * t, yc - xc * t, w, x0 + yc * t, x1 + yc * t))
    xs = sorted(r[0] for r in R); lo, hi = xs[len(xs) // 50], xs[-len(xs) // 50 - 1]
    G = [(sum(1 for r in R if r[3] < g < r[4]), g) for g in range(int(lo + 0.3 * (hi - lo)), int(lo + 0.7 * (hi - lo)), 4)]
    m = min(n for n, g in G); runs = []
    for n, g in G:
        if n == m and runs and runs[-1][1] == g - 4: runs[-1][1] = g
        elif n == m: runs.append([g, g])
    a, b = max(runs, key=lambda r: r[1] - r[0]); g = (a + b) // 2
    if numcol:
        num = lambda r: re.fullmatch(r'\d{1,3}[.,]?', r[2]) and lo + 0.3 * (hi - lo) < r[4] < lo + 0.8 * (hi - lo)
        E = collections.Counter(int(r[4]) // 12 for r in R if num(r))
        if E:
            k, n = E.most_common(1)[0]
            e = max(int(r[4]) for r in R if re.fullmatch(r'\d{1,3}[.,]?', r[2]) and int(r[4]) // 12 in (k, k + 1))
            if n >= 8: g = e + 8
    return W, hmed, t, g, R
def columns(fn, t_line=0.38, numcol=False):
    W, hmed, t, g, R = geometry(fn, numcol)
    if not W: return 0, 0, [], []
    L = lines([(r[0], r[1], r[2]) for r in R if r[0] < g], hmed, t_line)
    Rt = lines([(r[0], r[1], r[2]) for r in R if r[0] >= g], hmed, t_line)
    return math.degrees(math.atan(t)), g, L, Rt
