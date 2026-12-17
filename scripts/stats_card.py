"""Generates assets/github-stats.svg: a clean GitHub activity dashboard for the profile README.

Data: GitHub GraphQL API (see github_data.py).
- With the default Actions token, repository counts and languages cover public repositories only.
- With STATS_TOKEN (classic PAT, scopes read:user + repo), private repositories are included too.
Usage: GH_TOKEN=... python scripts/stats_card.py Tomi-Tom assets/github-stats.svg
"""
import datetime as dt
import sys
from xml.sax.saxutils import escape

from github_data import compute, fetch, monthly_commits


W, H = 960, 624
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
BG, CARD, BORDER, GRID = "#0D1117", "#161B22", "#30363D", "#21262D"
TXT, MUTED, FAINT = "#E6EDF3", "#8B949E", "#6E7681"
ACCENT = "#A960FF"
HEAT = ["#21262D", "#3A2466", "#5B34A6", "#8A4FE8", "#C69BFF"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
WEEKDAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]

CSS = f"""
text{{font-family:{FONT};}}
.h1{{font-size:20px;font-weight:600;fill:{TXT}}}
.h2{{font-size:14px;font-weight:600;fill:{TXT}}}
.lab{{font-size:11px;font-weight:600;letter-spacing:.08em;fill:{MUTED}}}
.num{{font-size:30px;font-weight:600;fill:{TXT};font-variant-numeric:tabular-nums}}
.sub{{font-size:12px;font-weight:500}}
.row{{font-size:13px;fill:{MUTED}}}
.val{{font-size:13px;font-weight:600;fill:{TXT};font-variant-numeric:tabular-nums}}
.tiny{{font-size:11px;fill:{FAINT}}}
.in{{animation:in .6s cubic-bezier(.2,.7,.2,1) both}}
.fade{{animation:fade .5s ease-out both}}
.gx{{animation:gx .7s cubic-bezier(.2,.7,.2,1) both;transform-box:fill-box;transform-origin:0 50%}}
.gy{{animation:gy .6s cubic-bezier(.2,.7,.2,1) both;transform-box:fill-box;transform-origin:50% 100%}}
.draw{{stroke-dasharray:1;stroke-dashoffset:1;animation:draw 1.2s ease-out .4s forwards}}
.ring{{animation:ring 1s ease-out both}}
@keyframes in{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes gx{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
@keyframes gy{{from{{transform:scaleY(0)}}to{{transform:scaleY(1)}}}}
@keyframes draw{{to{{stroke-dashoffset:0}}}}
"""


def fmt(n):
    return f"{n:,}"


def d(delay):
    return f' style="animation-delay:{delay:.2f}s"'


def card(x, y, w, h):
    return f'<rect x="{x+.5}" y="{y+.5}" width="{w-1}" height="{h-1}" rx="10" fill="{CARD}" stroke="{BORDER}"/>'


def t(x, y, s, cls, fill=None, anchor=None, extra=""):
    f = f' fill="{fill}"' if fill else ""
    a = f' text-anchor="{anchor}"' if anchor else ""
    return f'<text x="{x}" y="{y}" class="{cls}"{f}{a}{extra}>{escape(str(s))}</text>'


def donut(cx, cy, r, frac, color, delay):
    c = 2 * 3.14159265 * r
    on = c * max(0.0, min(1.0, frac))
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{GRID}" stroke-width="6"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" stroke-width="6" stroke-linecap="round" '
            f'stroke-dasharray="{on:.1f} {c:.1f}" transform="rotate(-90 {cx} {cy})" class="fade"{d(delay)}/>'
            f'<text x="{cx}" y="{cy+4}" class="tiny" text-anchor="middle" fill="{TXT}" font-weight="600">{round(frac*100)}%</text>')


def sparkline(x, y, w, h, values, color, delay, gid):
    if not values:
        return ""
    peak = max(values) or 1
    n = len(values)
    pts = [(x + i * w / (n - 1), y + h - (v / peak) * h) for i, v in enumerate(values)]
    line = "M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in pts)
    area = line + f" L{x+w:.1f} {y+h} L{x} {y+h} Z"
    return (f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{color}" stop-opacity=".35"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></linearGradient></defs>'
            f'<path d="{area}" fill="url(#{gid})" class="fade"{d(delay + .6)}/>'
            f'<path d="{line}" fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" pathLength="1" class="draw"{d(delay)}/>')


def render(s, login):
    out = [f'<rect width="{W}" height="{H}" rx="16" fill="{BG}"/>',
           f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="16" fill="none" stroke="{BORDER}"/>']
    add = out.append
    P = 24

    # header
    add(f'<text x="{P + 4}" y="44"><tspan class="h1">GitHub Activity</tspan><tspan class="row" dx="12">@{escape(login)}</tspan></text>')
    today = s["today"]
    add(t(W - P - 4, 44, f"Updated {MONTHS[today.month-1]} {today.day}, {today.year}", "tiny", anchor="end"))

    # KPI cards
    weekly = [sum(x["contributionCount"] for x in w["contributionDays"]) for w in s["weeks"]][-26:]
    merged_rate = s["merged"] / s["prs"] if s["prs"] else 0
    public = s["repos"] - s["private"]
    kpis = [
        ("CONTRIBUTIONS", fmt(s["contributions"]), "Last 12 months", ACCENT, "spark"),
        ("COMMITS", fmt(s["commits"]), f"~{round(s['commits'] / 52)} per week", "#22D3EE", "spark2"),
        ("PULL REQUESTS", fmt(s["prs"]), f"{fmt(s['merged'])} merged", "#FE428E", ("ring", merged_rate, "merged")),
        ("REPOSITORIES", fmt(s["repos"]), f"{s['private']} private · {public} public" if s["private"] else "Public repositories",
         "#F59E0B", ("ring", s["private"] / s["repos"], "private") if s["private"] and s["repos"] else None),
    ]
    cw, gap, cy, ch = 216, 16, 64, 112
    for i, (lab, num, sub, col, viz) in enumerate(kpis):
        x = P + i * (cw + gap)
        g = card(x, cy, cw, ch) + f'<rect x="{x+18}" y="{cy}" width="28" height="3" rx="1.5" fill="{col}"/>'
        g += t(x + 18, cy + 30, lab, "lab") + t(x + 18, cy + 70, num, "num") + t(x + 18, cy + 94, sub, "sub", fill=col)
        if viz == "spark":
            g += sparkline(x + 122, cy + 44, 76, 30, weekly, col, 0.5, "sg0")
        elif viz == "spark2":
            g += sparkline(x + 122, cy + 44, 76, 30, s.get("monthly_commits", []), col, 0.6, "sg1")
        elif viz:
            g += donut(x + cw - 40, cy + 52, 20, viz[1], col, 0.6 + i * .1)
            g += t(x + cw - 40, cy + 94, viz[2], "tiny", anchor="middle")
        add(f'<g class="in"{d(0.05 + i * 0.07)}>{g}</g>')

    # activity heatmap
    ay, ah = cy + ch + 16, 196
    g = card(P, ay, W - 2 * P, ah) + t(P + 20, ay + 32, "Contribution activity", "h2")
    vals = sorted(x["contributionCount"] for x in s["days"] if x["contributionCount"])
    q = [vals[int(len(vals) * f)] for f in (0.25, 0.5, 0.75)] if vals else [1, 2, 3]
    lx = W - P - 20 - (30 + 5 * 15 + 34)
    g += t(lx, ay + 32, "Less", "tiny")
    for j, c in enumerate(HEAT):
        g += f'<rect x="{lx + 30 + j*15}" y="{ay + 22}" width="11" height="11" rx="2.5" fill="{c}"/>'
    g += t(lx + 30 + 75 + 4, ay + 32, "More", "tiny")
    pitch, cell = 14, 11
    nweeks = len(s["weeks"])
    gw = 34 + nweeks * pitch - (pitch - cell)
    gx0 = P + (W - 2 * P - gw) // 2
    gx, gy = gx0 + 34, ay + 74
    for r, lab in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        g += t(gx0, gy + r * pitch + 9, lab, "tiny")
    last = None
    cells = []
    for wi, w in enumerate(s["weeks"]):
        mo = int(w["contributionDays"][0]["date"][5:7])
        if mo != last:
            if last is not None and wi < nweeks - 2:
                g += t(gx + wi * pitch, ay + 62, MONTHS[mo - 1], "tiny")
            last = mo
        col = ""
        for x in w["contributionDays"]:
            c = x["contributionCount"]
            lvl = 0 if c == 0 else 1 + sum(c > th for th in q)
            col += f'<rect x="{gx + wi*pitch}" y="{gy + x["weekday"]*pitch}" width="{cell}" height="{cell}" rx="2.5" fill="{HEAT[lvl]}"/>'
        cells.append(f'<g class="fade"{d(0.35 + wi * 0.012)}>{col}</g>')
    add(f'<g class="in"{d(0.3)}>{g}{"".join(cells)}</g>')

    # bottom row
    by, bh, bw, bg = ay + ah + 16, 204, 292, 18
    cols = [P + i * (bw + bg) for i in range(3)]

    # highlights
    x = cols[0]
    td = s["top_day"]
    tdd = dt.date.fromisoformat(td["date"])
    rows = [("Current streak", f"{s['cur']} days", "#3FB950"),
            ("Longest streak", f"{s['best']} days", None),
            ("Active days", f"{s['active']} / {s['span']}", None),
            ("Best day", f"{fmt(td['contributionCount'])} · {MONTHS[tdd.month-1]} {tdd.day}", None),
            ("Most active weekday", WEEKDAYS[max(s['weekday'], key=s['weekday'].get)], None),
            ("New repos this year", f"{s['new_repos']}", None)]
    g = card(x, by, bw, bh) + t(x + 20, by + 32, "Highlights", "h2")
    for i, (k_, v, col) in enumerate(rows):
        yy = by + 62 + i * 24
        g += t(x + 20, yy, k_, "row") + t(x + bw - 20, yy, v, "val", fill=col, anchor="end")
        if i < len(rows) - 1:
            g += f'<rect x="{x+20}" y="{yy + 8}" width="{bw - 40}" height="1" fill="{GRID}"/>'
    add(f'<g class="in"{d(0.5)}>{g}</g>')

    # languages
    x = cols[1]
    g = card(x, by, bw, bh) + t(x + 20, by + 32, "Languages", "h2")
    tot = sum(s["langs"].values()) or 1
    top = s["langs"].most_common(4)
    segs = top + [("Other", tot - sum(v for _, v in top))]
    bx, bwid = x + 20, bw - 40
    g += f'<clipPath id="lb"><rect x="{bx}" y="{by + 50}" width="{bwid}" height="10" rx="5"/></clipPath><g clip-path="url(#lb)"><g class="gx"{d(0.8)}>'
    xx = bx
    for j, (n, v) in enumerate(segs):
        w = bx + bwid - xx if j == len(segs) - 1 else bwid * v / tot
        colr = "#484F58" if n == "Other" else s["colors"].get(n, "#484F58")
        g += f'<rect x="{xx:.1f}" y="{by + 50}" width="{max(w, 0):.1f}" height="10" fill="{colr}"/>'
        xx += w
    g += "</g></g>"
    for j, (n, v) in enumerate(segs):
        yy = by + 90 + j * 24
        colr = "#484F58" if n == "Other" else s["colors"].get(n, "#484F58")
        g += f'<circle cx="{bx + 5}" cy="{yy - 4}" r="5" fill="{colr}"/>' + t(bx + 18, yy, n, "row", fill=TXT)
        g += t(bx + bwid, yy, f"{v*100/tot:.1f}%", "val", fill=MUTED, anchor="end")
    add(f'<g class="in"{d(0.58)}>{g}</g>')

    # monthly
    x = cols[2]
    mv = list(s["months"].values())
    peak = max(mv) or 1
    pi = mv.index(peak)
    keys = list(s["months"].keys())
    g = card(x, by, bw, bh) + t(x + 20, by + 32, "Monthly contributions", "h2")
    g += t(x + bw - 20, by + 32, f"Peak {MONTHS[int(keys[pi][5:7])-1]} · {fmt(peak)}", "tiny", anchor="end")
    n = len(mv)
    inner = bw - 40
    mp = inner / n
    barw = mp - 6
    base = by + 172
    g += f'<rect x="{x+20}" y="{base}" width="{inner}" height="1" fill="{BORDER}"/>'
    for i, v in enumerate(mv):
        h = max(2, 104 * v / peak)
        bxx = x + 20 + i * mp + 3
        colr = ACCENT if i == pi else ("#3A2466" if i == n - 1 else "#5B34A6")
        g += f'<rect x="{bxx:.1f}" y="{base - h:.1f}" width="{barw:.1f}" height="{h:.1f}" rx="3" fill="{colr}" class="gy"{d(0.85 + i * 0.04)}/>'
        g += t(round(bxx + barw / 2, 1), base + 18, MONTHS[int(keys[i][5:7]) - 1][0], "tiny", anchor="middle")
    add(f'<g class="in"{d(0.66)}>{g}</g>')

    alt = (f"GitHub activity for {login}: {s['contributions']} contributions and {s['commits']} commits in the last 12 months, "
           f"{s['prs']} pull requests, {s['repos']} repositories.")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{escape(alt)}">'
            f'<title>{escape(alt)}</title><style>{CSS}</style>{"".join(out)}</svg>')


if __name__ == "__main__":
    login, out = sys.argv[1], sys.argv[2]
    stats = compute(fetch(login))
    stats["monthly_commits"] = monthly_commits(login, stats["today"])
    with open(out, "w", encoding="utf-8") as f:
        f.write(render(stats, login))
    print(out)
