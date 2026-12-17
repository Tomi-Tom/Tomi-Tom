"""Pixel-art SVG toolkit shared by the profile generators: 5x7 pixel font, sprites, CSS keyframe helpers."""
import sys

T = 20.0
W, H = 960, 400
CSS = []
_n = [0]

BG = "#0D1117"; PANEL = "#161B22"; LINE = "#30363D"
PURPLE = "#A960FF"; PINK = "#FE428E"; CYAN = "#22D3EE"; ORANGE = "#F59E0B"
GREEN = "#3FB950"; RED = "#F85149"; TXT = "#E6EDF3"; GRAY = "#8B949E"
INK = "#0D1117"; DGREEN = "#1A7F37"; DRED = "#CF222E"

FONT = {
 'A':"01110 10001 10001 11111 10001 10001 10001", 'B':"11110 10001 10001 11110 10001 10001 11110",
 'C':"01110 10001 10000 10000 10000 10001 01110", 'D':"11110 10001 10001 10001 10001 10001 11110",
 'E':"11111 10000 10000 11110 10000 10000 11111", 'F':"11111 10000 10000 11110 10000 10000 10000",
 'G':"01110 10001 10000 10111 10001 10001 01111", 'H':"10001 10001 10001 11111 10001 10001 10001",
 'I':"01110 00100 00100 00100 00100 00100 01110", 'J':"00111 00010 00010 00010 00010 10010 01100",
 'K':"10001 10010 10100 11000 10100 10010 10001", 'L':"10000 10000 10000 10000 10000 10000 11111",
 'M':"10001 11011 10101 10101 10001 10001 10001", 'N':"10001 10001 11001 10101 10011 10001 10001",
 'O':"01110 10001 10001 10001 10001 10001 01110", 'P':"11110 10001 10001 11110 10000 10000 10000",
 'Q':"01110 10001 10001 10001 10101 10010 01101", 'R':"11110 10001 10001 11110 10100 10010 10001",
 'S':"01111 10000 10000 01110 00001 00001 11110", 'T':"11111 00100 00100 00100 00100 00100 00100",
 'U':"10001 10001 10001 10001 10001 10001 01110", 'V':"10001 10001 10001 10001 10001 01010 00100",
 'W':"10001 10001 10001 10101 10101 10101 01010", 'X':"10001 10001 01010 00100 01010 10001 10001",
 'Y':"10001 10001 01010 00100 00100 00100 00100", 'Z':"11111 00001 00010 00100 01000 10000 11111",
 '0':"01110 10001 10011 10101 11001 10001 01110", '1':"00100 01100 00100 00100 00100 00100 01110",
 '2':"01110 10001 00001 00010 00100 01000 11111", '3':"11111 00010 00100 00010 00001 10001 01110",
 '4':"00010 00110 01010 10010 11111 00010 00010", '5':"11111 10000 11110 00001 00001 10001 01110",
 '6':"00110 01000 10000 11110 10001 10001 01110", '7':"11111 00001 00010 00100 01000 01000 01000",
 '8':"01110 10001 10001 01110 10001 10001 01110", '9':"01110 10001 10001 01111 00001 00010 01100",
 '!':"00100 00100 00100 00100 00100 00000 00100", '.':"00000 00000 00000 00000 00000 01100 01100",
 ':':"00000 01100 01100 00000 01100 01100 00000", '/':"00001 00001 00010 00100 01000 10000 10000",
 '-':"00000 00000 00000 11111 00000 00000 00000", '>':"01000 00100 00010 00001 00010 00100 01000",
 '?':"01110 10001 00001 00010 00100 00000 00100", '&':"01100 10010 10100 01000 10101 10010 01101",
 ',':"00000 00000 00000 00000 01100 00100 01000", '@':"01110 10001 10111 10101 10111 10000 01110",
 '%':"11001 11010 00010 00100 01000 01011 10011", '(':"00010 00100 01000 01000 01000 00100 00010", ')':"01000 00100 00010 00010 00010 00100 01000",
 "'":"00100 00100 01000 00000 00000 00000 00000", ' ':"00000 00000 00000 00000 00000 00000 00000",
}
FONT = {k: v.split() for k, v in FONT.items()}


# ---------- primitives ----------
def sprite(rows, pal, x, y, s):
    by = {}
    for r, row in enumerate(rows):
        c = 0
        while c < len(row):
            ch = row[c]
            if ch not in pal:
                c += 1
                continue
            st = c
            while c < len(row) and row[c] == ch:
                c += 1
            n = (c - st) * s
            by.setdefault(pal[ch], []).append(f"M{x+st*s} {y+r*s}h{n}v{s}h-{n}z")
    return "".join(f'<path fill="{col}" d="{"".join(d)}"/>' for col, d in by.items())


def text(s_, x, y, sz, color):
    rows = [""] * 7
    for ch in s_.upper():
        g = FONT.get(ch, FONT[' '])
        for i in range(7):
            rows[i] += g[i].replace('0', '.').replace('1', 'X') + '.'
    return sprite(rows, {'X': color}, x, y, sz)


def tw(s_, sz):
    return (len(s_) * 6 - 1) * sz


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"{extra}/>'


def notched(x, y, w, h, u, fill):
    return rect(x + u, y, w - 2 * u, h, fill) + rect(x, y + u, w, h - 2 * u, fill)


def bubble(x, y, w, h, tail_x, u=4, fill=TXT, border=PURPLE):
    out = notched(x, y, w, h, u, border) + notched(x + u, y + u, w - 2 * u, h - 2 * u, u, fill)
    out += rect(tail_x, y + h, 3 * u, u, border) + rect(tail_x, y + h + u, 2 * u, u, border) + rect(tail_x, y + h + 2 * u, u, u, border)
    out += rect(tail_x + u, y + h - u, u, u, fill)
    return out


# ---------- animation helpers ----------
def anim(frames, ease=None, dur=T, cls_extra=""):
    _n[0] += 1
    name = f"k{_n[0]}"
    frames = sorted(frames, key=lambda f: f[0])
    if frames[0][0] > 0:
        frames = [(0, frames[0][1])] + frames
    if frames[-1][0] < dur:
        frames = frames + [(dur, frames[-1][1])]
    parts = []
    for t, p in frames:
        decl = ";".join(f"{k}:{v}" for k, v in p.items())
        if ease:
            decl += f";animation-timing-function:{ease}"
        parts.append(f"{t/dur*100:.3f}%{{{decl}}}")
    CSS.append(f"@keyframes {name}{{{''.join(parts)}}}")
    CSS.append(f".{name}{{animation:{name} {dur}s linear infinite{cls_extra}}}")
    return name


def vis(windows, fade=0.12, lo=0, hi=1, ease=None):
    fr = [(0, {'opacity': lo})]
    for a, b in windows:
        if a <= 0:
            fr[0] = (0, {'opacity': hi})
        else:
            fr += [(max(a - fade, 0.001), {'opacity': lo}), (a, {'opacity': hi})]
        if b >= T:
            fr += [(T, {'opacity': hi})]
        else:
            fr += [(b, {'opacity': hi}), (min(b + fade, T - 0.001), {'opacity': lo})]
    if fr[-1][0] < T:
        fr.append((T, {'opacity': lo}))
    return anim(fr, ease)


def G(cls, inner, tr=None):
    t = f' transform="translate({tr[0]} {tr[1]})"' if tr else ""
    c = f' class="{cls}"' if cls else ""
    return f"<g{c}{t}>{inner}</g>"


def shown(windows, inner, fade=0.12):
    return G(vis(windows, fade), inner)


def mv(points, ease="ease-in-out"):
    """points: (t, x, y[, opacity]) -> translate keyframes."""
    fr = []
    for p in points:
        d = {'transform': f"translate({p[1]}px,{p[2]}px)"}
        if len(p) > 3:
            d['opacity'] = p[3]
        fr.append((p[0], d))
    return anim(fr, ease)


def ambient(name, body, dur, delay=0):
    CSS.append(f"@keyframes {name}{{{body}}}")
    return f"animation:{name} {dur}s steps(1,end) {delay}s infinite"


