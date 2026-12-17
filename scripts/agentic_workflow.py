"""Generates assets/agentic-workflow.svg: a looping pixel-art scene of a developer supervising an agentic workflow.
Scenes (20 s loop): BRIEF -> PLAN -> BUILD -> REVIEW -> SHIP. Pure SVG + CSS keyframes, so it animates inside a README <img>.
Usage: python scripts/agentic_workflow.py assets/agentic-workflow.svg"""
import random
import sys

from pixelkit import *  # noqa: F401,F403
from pixelkit import CSS, T, W, H

# ---------- sprites ----------
DEV = ["....KKKKKKKK....", "...KHHHHHHHHK...", "..KHHHHHHHHHHK..", "..KHHHSSSSHHHK..",
       ".GKHSSSSSSSSHKG.", ".GKSSESSSSESSKG.", ".GKSSESSSSESSKG.", ".GKSSSSSSSSSSKG.",
       "..KSsSSKKSSsSK..", "...KSSSSSSSSK...", "....KKSSSSKK....", "..KKPPPSSPPPKK..",
       ".KPPPPPPPPPPPPK.", "KPPPPPWPPWPPPPPK", "KPPPPPWPPWPPPPPK", "KPPPPPPPPPPPPPPK"]
DEV_PAL = {'K': "#1B1027", 'H': "#5A3A2A", 'S': "#F2C09B", 's': "#D99A73", 'E': "#1B1027",
           'P': PURPLE, 'W': TXT, 'G': GRAY}

ORCH = ["...Y..YY..Y...", "...YYYYYYYY...", "..KKKKKKKKKK..", ".KCCCCCCCCCCK.", ".KCVVVVVVVVCK.",
        ".KCVLLVVLLVCK.", ".KCVVVVVVVVCK.", ".KCVVVLLVVVCK.", ".KCCCCCCCCCCK.", "..KKKKKKKKKK..",
        "...KDDDDDDK...", "..KDCCAACCDK..", "..KDDDDDDDDK.."]
BOT = [".....AA.....", ".....KK.....", "..KKKKKKKK..", ".KCCCCCCCCK.", ".KCVVVVVVCK.",
       ".KCVLVVLVCK.", ".KCVVVVVVCK.", ".KCCCCCCCCK.", "..KKKKKKKK..", "...KDDDDK...",
       "..KDCAACDK..", "..KDDDDDDK.."]


def shade(hexc, f):
    h = hexc.lstrip('#')
    r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return "#%02X%02X%02X" % (int(r * f), int(g * f), int(b * f))


def bot_pal(c):
    return {'K': "#4B5563", 'C': c, 'D': shade(c, 0.6), 'V': "#0B0F14", 'L': TXT, 'A': TXT, 'Y': "#FACC15"}


ROCKET = ["....RR....", "...RWWR...", "..RWWWWR..", "..WWWWWW..", "..WWBBWW..", "..WBCCBW..",
          "..WBCCBW..", "..WWBBWW..", "..WWWWWW..", "..WWWWWW..", ".RWWWWWWR.", "RRWWWWWWRR",
          "RR.WWWW.RR", "R..GGGG..R", "...G..G..."]
ROCKET_PAL = {'R': PINK, 'W': TXT, 'B': GRAY, 'C': CYAN, 'G': "#6E7681"}
FLAME_A = ["..YOOY..", "..YOOY..", "...OO...", "...Y....", "........"]
FLAME_B = ["..OYYO..", "..YOOY..", "..YOOY..", "....O...", "....Y..."]
FLAME_PAL = {'Y': "#FACC15", 'O': "#FB923C"}
LENS = ["..WWWW...", ".W....W..", "W..CC..W.", "W.C....W.", "W......W.", ".W....W..",
        "..WWWWO..", "......OO.", ".......OO"]
LENS_PAL = {'W': TXT, 'C': CYAN, 'O': ORANGE}
MUG = ["QQQQQ..", "QPPPQQQ", "QPPPQ.Q", "QPPPQQQ", "QPPPQ..", ".QQQ..."]
TICKET = ["PPPPPP", "QQQQQQ", "QKKKQQ", "QQQQQQ", "QKKKKQ", "QQQQQQ", "QKKQQQ", "QQQQQQ"]


def card(color):
    return sprite(TICKET, {'P': color, 'Q': TXT, 'K': GRAY}, 0, 0, 3)


# ---------- scene build ----------
def build():
    random.seed(7)
    body = []
    add = body.append

    # background + frame
    add(rect(0, 0, W, H, BG))
    stars = []
    for i in range(22):
        sx, sy = random.randrange(270, 940, 4), random.randrange(64, 330, 4)
        if 600 < sx and sy < 60:
            continue
        st = ambient(f"tw{i}", "0%{opacity:.15}50%{opacity:.7}", round(random.uniform(1.6, 3.4), 2), round(random.uniform(0, 2), 2))
        stars.append(f'<rect x="{sx}" y="{sy}" width="4" height="4" fill="{GRAY}" style="{st}"/>')
    add("".join(stars))
    add(f'<rect x="4" y="4" width="{W-8}" height="{H-8}" fill="none" stroke="{LINE}" stroke-width="4"/>')

    # title + captions
    add(text("AGENTIC WORKFLOW", 24, 20, 3, PURPLE))
    add(text("// HUMAN IN THE LOOP", 324, 27, 2, GRAY))
    caps = ["THE DEV WRITES THE BRIEF", "AGENTS PLAN THE WORK", "AGENTS BUILD IN PARALLEL",
            "THE DEV REVIEWS & STEERS", "THE DEV APPROVES & SHIPS"]
    for i, c in enumerate(caps):
        a, b = i * 4.0, i * 4.0 + 3.95
        add(shown([(a, b)], text(c, 936 - tw(c, 2), 24, 2, TXT), 0.1))

    # focus brackets (who is acting)
    def brackets(x0, y0, x1, y1, col):
        L, t = 20, 4
        return "".join([rect(x0, y0, L, t, col), rect(x0, y0, t, L, col), rect(x1 - L, y0, L, t, col), rect(x1 - t, y0, t, L, col),
                        rect(x0, y1 - t, L, t, col), rect(x0, y1 - L, t, L, col), rect(x1 - L, y1 - t, L, t, col), rect(x1 - t, y1 - L, t, L, col)])
    add(G(vis([(0, 3.95), (12, 19.95)], 0.2, lo=0.12), brackets(14, 62, 250, 340, PURPLE)))
    add(G(vis([(4, 11.95)], 0.2, lo=0.12), brackets(258, 62, 946, 340, CYAN)))

    # ---- developer zone ----
    dx, dy, ds = 82, 138, 6
    add(sprite(DEV, DEV_PAL, dx, dy, ds))
    blink = vis([(1.6, 1.75), (6.3, 6.45), (10.6, 10.75), (13.4, 13.55), (18.8, 18.95)], 0.01)
    add(G(blink, rect(dx + 5*ds, dy + 5*ds, ds, ds, DEV_PAL['S']) + rect(dx + 10*ds, dy + 5*ds, ds, ds, DEV_PAL['S'])))
    # desk
    add(rect(44, 222, 184, 12, "#6E4A2E") + rect(44, 222, 184, 4, "#8B5E3C") + rect(56, 234, 8, 70, "#4A3020") + rect(208, 234, 8, 70, "#4A3020"))
    add(rect(28, 304, 216, 4, LINE))
    # hands (typing)

    def typing(windows, phase):
        fr = [(0, {'transform': 'translate(0px,0px)'})]
        for a, b in windows:
            t, k = a, phase
            while t < b:
                fr.append((t, {'transform': f"translate(0px,{-4 if k % 2 else 0}px)"}))
                t += 0.12
                k += 1
            fr.append((b, {'transform': 'translate(0px,0px)'}))
        return anim(fr, "steps(1,end)")
    tw_ = [(0.5, 2.1), (14.1, 14.8)]
    add(G(typing(tw_, 0), rect(96, 212, 8, 8, DEV_PAL['S'])))
    add(G(typing(tw_, 1), rect(160, 212, 8, 8, DEV_PAL['S'])))
    # laptop (back)
    add(rect(104, 188, 56, 34, "#C9D1D9") + rect(108, 192, 48, 26, "#AEB7C2") + sprite(["X.X", ".X.", "X.X"], {'X': PURPLE}, 126, 199, 4))
    add(rect(100, 220, 64, 4, "#6E7681"))
    # mug + steam
    add(sprite(MUG, {'Q': TXT, 'P': PURPLE}, 182, 198, 4))
    steam = ambient("steam", "0%{transform:translate(0,0);opacity:0}20%{opacity:.8}60%{transform:translate(0,-8px);opacity:.5}100%{transform:translate(0,-16px);opacity:0}", 2.2)
    add(f'<g style="{steam.replace("steps(1,end)", "linear")}">{rect(186, 186, 4, 4, GRAY)}{rect(194, 180, 4, 4, GRAY)}</g>')
    add(text("DEV", 130 - tw("DEV", 3) // 2, 314, 3, PURPLE))
    # role label below
    # dev speech bubble
    bx, by_, bw, bh = 24, 62, 208, 64
    frame = bubble(bx, by_, bw, bh, 124)
    add(shown([(0.3, 3.9), (8.2, 11.8), (12.1, 19.6)], frame))

    def say(lines, a, b, colors=None):
        out = ""
        for i, ln in enumerate(lines):
            col = (colors or [INK] * len(lines))[i]
            out += text(ln, bx + 16, by_ + 14 + i * 22, 2, col)
        return shown([(a, b)], out, 0.08)
    # typed brief
    add(shown([(0.3, 3.9)], text("NEW TASK:", bx + 16, by_ + 14, 2, GRAY), 0.08))
    brief = "ADD DARK MODE"
    for i, ch in enumerate(brief):
        if ch == ' ':
            continue
        t0 = 0.55 + i * 0.12
        add(shown([(t0, 3.9)], text(ch, bx + 16 + i * 12, by_ + 36, 2, INK), 0.01))
    add(say(["MONITORING", "THE AGENTS..."], 8.2, 11.8, [INK, GRAY]))
    add(say(["REVIEWING", "EACH DIFF..."], 12.1, 14.1, [INK, GRAY]))
    add(say(["TESTS AGENT:", "FIX EDGE CASE"], 14.1, 15.4, [DRED, INK]))
    add(say(["ALL CHECKS OK", "LGTM!"], 15.4, 16.5, [GRAY, DGREEN]))
    add(shown([(16.5, 19.6)], text("SHIP IT!", bx + (bw - tw("SHIP IT!", 3)) // 2, by_ + 22, 3, PURPLE), 0.08))

    # dev -> orchestrator link
    march = ambient("march", "0%{stroke-dashoffset:0}100%{stroke-dashoffset:-16}", 0.6).replace("steps(1,end)", "linear")
    add(f'<line x1="232" y1="214" x2="298" y2="214" stroke="{PURPLE}" stroke-width="4" stroke-dasharray="8 8" style="{march}" opacity=".7"/>')

    # ---- orchestrator ----
    ox, oy, os_ = 300, 176, 6
    obounce = anim([(0, {'transform': 'translate(0px,0px)'}), (3.55, {'transform': 'translate(0px,0px)'}),
                    (3.7, {'transform': 'translate(0px,-8px)'}), (3.9, {'transform': 'translate(0px,0px)'}),
                    (18.3, {'transform': 'translate(0px,0px)'}), (18.55, {'transform': 'translate(0px,-12px)'}),
                    (18.8, {'transform': 'translate(0px,0px)'}), (19.05, {'transform': 'translate(0px,-12px)'}),
                    (19.3, {'transform': 'translate(0px,0px)'})], "ease-in-out")
    glow = vis([(3.6, 4.4)], 0.2)
    add(G(obounce, sprite(ORCH, bot_pal(PURPLE), ox, oy, os_) + G(glow, f'<rect x="{ox-8}" y="{oy-8}" width="{14*os_+16}" height="{13*os_+16}" fill="none" stroke="{PURPLE}" stroke-width="4" stroke-dasharray="8 8"/>')))
    add(text("ORCHESTRATOR", ox + 42 - tw("ORCHESTRATOR", 2) // 2, 266, 2, GRAY))
    # orchestrator plan bubble
    pbx, pby, pbw, pbh = 262, 62, 180, 100
    plan = bubble(pbx, pby, pbw, pbh, 330, border=CYAN)
    add(shown([(4.2, 7.9)], plan))
    add(shown([(4.4, 7.9)], text("THE PLAN:", pbx + 16, pby + 12, 2, INK), 0.08))
    agents = [("UI", CYAN, 78), ("API", ORANGE, 168), ("TESTS", PINK, 258)]
    for i, (nm, col, ay) in enumerate(agents):
        t0 = 4.9 + i * 0.7
        add(shown([(t0, 7.9)], rect(pbx + 16, pby + 34 + i * 20, 12, 12, col) + text(f"{nm}", pbx + 36, pby + 33 + i * 20, 2, INK), 0.08))

    # link lines orchestrator -> agents
    links = f'<path d="M386 214H470M470 102V282M470 102H536M470 192H536M470 282H536" fill="none" stroke="{CYAN}" stroke-width="4" stroke-dasharray="8 8" style="{march}" opacity=".6"/>'
    add(shown([(4.8, 19.7)], links, 0.2))

    # task cards fly to agents
    for i, (nm, col, ay) in enumerate(agents):
        t0 = 4.8 + i * 0.7
        cy = ay + 12 - 202
        cls = mv([(0, 0, 0, 0), (t0 - 0.01, 0, 0, 0), (t0, 0, 0, 1), (t0 + 0.2, 74, 0, 1),
                  (t0 + 0.4, 74, cy, 1), (t0 + 0.6, 138, cy, 1), (t0 + 0.65, 138, cy, 0)])
        add(G(None, G(cls, card(col)), (388, 202)))

    # ---- agents + terminals ----
    for i, (nm, col, ay) in enumerate(agents):
        ax = 540
        arrive = 4.8 + i * 0.7 + 0.62
        pop = anim([(0, {'opacity': 0, 'transform': 'translate(0px,-10px)'}), (arrive, {'opacity': 0, 'transform': 'translate(0px,-10px)'}),
                    (arrive + 0.2, {'opacity': 1, 'transform': 'translate(0px,0px)'}), (19.65, {'opacity': 1, 'transform': 'translate(0px,0px)'}),
                    (19.9, {'opacity': 0, 'transform': 'translate(0px,0px)'})], "ease-out")
        # bob while working + celebrate jumps
        fr = [(0, {'transform': 'translate(0px,0px)'})]
        work = [(8.0, 11.0 + i * 0.4)] + ([(14.4, 15.3)] if nm == "TESTS" else [])
        for a, b in work:
            t, k = a + i * 0.1, 0
            while t < b:
                fr.append((t, {'transform': f"translate(0px,{-4 if k % 2 else 0}px)"}))
                t += 0.25
                k += 1
            fr.append((b, {'transform': 'translate(0px,0px)'}))
        for j in range(3):
            t = 18.3 + i * 0.08 + j * 0.42
            fr += [(t, {'transform': 'translate(0px,0px)'}), (t + 0.2, {'transform': 'translate(0px,-14px)'}), (t + 0.4, {'transform': 'translate(0px,0px)'})]
        bob = anim(fr, "steps(1,end)")
        antenna = ambient(f"ant{i}", "0%{opacity:1}50%{opacity:.2}", 0.9 + i * 0.2)
        spr = sprite(BOT, bot_pal(col), ax, ay, 4)
        lab = text(nm, ax + 24 - tw(nm, 2) // 2, ay + 54, 2, col)
        add(G(pop, G(bob, spr + f'<rect x="{ax+20}" y="{ay}" width="8" height="4" fill="{col}" style="{antenna}"/>') + lab))

        # terminal
        tx, ty = 612, ay - 8
        term = notched(tx, ty, 324, 64, 4, col) + notched(tx + 4, ty + 4, 316, 56, 4, "#0B0F14")
        term += rect(tx + 4, ty + 4, 316, 10, shade(col, 0.35))
        term += rect(tx + 10, ty + 7, 4, 4, RED) + rect(tx + 18, ty + 7, 4, 4, ORANGE) + rect(tx + 26, ty + 7, 4, 4, GREEN)
        inner = ""
        codecols = [PURPLE, CYAN, TXT, ORANGE, PINK, GREEN, GRAY]
        start = 8.15 + i * 0.15
        for ln in range(4):
            segs, x = "", tx + 12 + (8 if ln in (1, 2) else 0)
            for _ in range(random.randint(2, 4)):
                w = random.choice([12, 16, 20, 28, 36])
                segs += rect(x, ty + 18 + ln * 8, w, 4, random.choice(codecols))
                x += w + 4
            inner += shown([(start + ln * 0.6, 16.4)], segs, 0.01)
        # progress bar
        pbx0, pby0, pbw0 = tx + 12, ty + 52, 300
        inner += rect(pbx0, pby0, pbw0, 6, "#21262D")
        done = 11.0 + i * 0.4
        grow = anim([(0, {'transform': 'scaleX(0)'}), (8.0, {'transform': 'scaleX(0)'}), (done, {'transform': 'scaleX(1)'}), (T, {'transform': 'scaleX(1)'})], "steps(12,end)", cls_extra=";transform-box:fill-box;transform-origin:0 50%")
        main_bar = f'<rect class="{grow}" x="{pbx0}" y="{pby0}" width="{pbw0}" height="6" fill="{col}"/>'
        if nm == "TESTS":
            inner += G(vis([(0.01, 14.1)], 0.01), main_bar)
            regrow = anim([(0, {'transform': 'scaleX(0)'}), (14.4, {'transform': 'scaleX(0)'}), (15.3, {'transform': 'scaleX(1)'}), (T, {'transform': 'scaleX(1)'})], "steps(10,end)", cls_extra=";transform-box:fill-box;transform-origin:0 50%")
            inner += f'<rect class="{regrow}" x="{pbx0}" y="{pby0}" width="{pbw0}" height="6" fill="{GREEN}"/>'
            inner += shown([(14.1, 15.35)], notched(tx, ty, 324, 64, 4, "none").replace('fill="none"', f'fill="none" stroke="{RED}" stroke-width="4"'), 0.05)
        else:
            inner += main_bar
        # status
        sx = tx + 308
        rev = {"UI": 13.0, "API": 13.6, "TESTS": 14.1}[nm]
        st = shown([(8.0, done)], text("...", sx - tw("...", 2), ty + 20, 2, GRAY), 0.01)
        st += shown([(done, rev)], text("DONE", sx - tw("DONE", 2), ty + 20, 2, TXT), 0.01)
        if nm == "TESTS":
            st += shown([(rev, 14.4)], text("FIX", sx - tw("FIX", 2), ty + 20, 2, RED), 0.01)
            st += shown([(14.4, 15.35)], text("...", sx - tw("...", 2), ty + 20, 2, ORANGE), 0.01)
            st += shown([(15.35, 16.4)], text("OK", sx - tw("OK", 2), ty + 20, 2, GREEN), 0.01)
        else:
            st += shown([(rev, 16.4)], text("OK", sx - tw("OK", 2), ty + 20, 2, GREEN), 0.01)
        add(shown([(7.7, 16.4)], term + inner + st, 0.25))

    # magnifier (review)
    lens = mv([(0, 0, 0, 0), (12.2, 0, 0, 0), (12.35, 0, 0, 1), (12.8, 110, 30, 1), (13.0, 118, 34, 1),
               (13.35, 110, 120, 1), (13.6, 118, 124, 1), (13.9, 110, 210, 1), (14.1, 118, 214, 1), (14.35, 118, 214, 0)])
    add(G(None, G(lens, sprite(LENS, LENS_PAL, 0, 0, 4)), (600, 60)))
    # steer card dev -> tests agent
    steer = mv([(0, 0, 0, 0), (14.15, 0, 0, 0), (14.2, 0, 0, 1), (14.8, 296, 86, 1), (14.9, 296, 86, 0)])
    add(G(None, G(steer, card(RED)), (236, 190)))

    # ---- ship ----
    pad = rect(724, 316, 100, 8, "#6E7681") + rect(732, 324, 8, 16, "#4B5563") + rect(808, 324, 8, 16, "#4B5563")
    add(shown([(16.5, 19.7)], pad, 0.25))
    shake = []
    t, k = 16.6, 0
    while t < 17.3:
        shake.append((t, {'transform': f"translate({2 if k % 2 else -2}px,0px)"}))
        t += 0.06
        k += 1
    launch = anim([(0, {'transform': 'translate(0px,0px)'})] + shake +
                  [(17.3, {'transform': 'translate(0px,0px)'}), (18.6, {'transform': 'translate(0px,-440px)'}), (T, {'transform': 'translate(0px,-440px)'})], "ease-in")
    flicker = ambient("flick", "0%{opacity:1}50%{opacity:0}", 0.16)
    flicker2 = ambient("flick2", "0%{opacity:0}50%{opacity:1}", 0.16)
    rocket = sprite(ROCKET, ROCKET_PAL, 749, 240, 5)
    flame = (f'<g style="{flicker}">{sprite(FLAME_A, FLAME_PAL, 754, 315, 5)}</g>'
             f'<g style="{flicker2}">{sprite(FLAME_B, FLAME_PAL, 754, 315, 5)}</g>')
    add(shown([(16.5, 19.0)], G(launch, rocket + shown([(16.95, 19.0)], flame, 0.05)), 0.2))
    # smoke
    for j, (sx_, dxx) in enumerate([(730, -40), (760, -20), (790, 20), (816, 40), (744, -56), (800, 56)]):
        a = 17.0 + j * 0.08
        cls = mv([(0, 0, 0, 0), (a, 0, 0, 0), (a + 0.05, 0, 0, 0.8), (a + 1.0, dxx, -16, 0.0)], "ease-out")
        add(G(None, G(cls, rect(0, 0, 12, 12, GRAY)), (sx_, 304)))
    # banner
    ban = "DEPLOYED!"
    sub = "DARK MODE IS LIVE"
    pop = anim([(0, {'opacity': 0, 'transform': 'translate(0px,12px)'}), (18.3, {'opacity': 0, 'transform': 'translate(0px,12px)'}),
                (18.5, {'opacity': 1, 'transform': 'translate(0px,0px)'}), (19.65, {'opacity': 1, 'transform': 'translate(0px,0px)'}),
                (19.85, {'opacity': 0, 'transform': 'translate(0px,0px)'})], "ease-out")
    add(G(pop, text(ban, 774 - tw(ban, 4) // 2, 132, 4, GREEN) + text(sub, 774 - tw(sub, 2) // 2, 180, 2, TXT)))
    # confetti
    cols = [PURPLE, PINK, CYAN, ORANGE, GREEN, "#FACC15"]
    for j in range(30):
        x0 = random.randrange(620, 932, 4)
        a = 18.3 + random.uniform(0, 0.6)
        dur = random.uniform(0.9, 1.3)
        drift = random.choice([-24, -12, 12, 24])
        cls = mv([(0, 0, 0, 0), (a, 0, 0, 0), (a + 0.02, 0, 0, 1), (min(a + dur, 19.85), drift, random.randrange(180, 270, 4), 1), (min(a + dur, 19.85) + 0.1, drift, 270, 0)], "linear")
        add(G(None, G(cls, rect(0, 0, 8, 8, random.choice(cols))), (x0, 70)))

    # ---- step bar ----
    steps = ["1 BRIEF", "2 PLAN", "3 BUILD", "4 REVIEW", "5 SHIP"]
    for i, s_ in enumerate(steps):
        x = 24 + i * 188
        a, b = i * 4.0, i * 4.0 + 4.0
        base = notched(x, 352, 160, 30, 4, LINE) + notched(x + 4, 356, 152, 22, 4, PANEL)
        fr = [(0, {'opacity': 1 if a == 0 else 0})]
        if a > 0:
            fr += [(a - 0.05, {'opacity': 0}), (a, {'opacity': 1})]
        fr += [(b - 0.05, {'opacity': 1}), (b, {'opacity': .3 if b < T else 1}), (T - 0.05, {'opacity': .3 if b < T else 1}), (T, {'opacity': 0 if b < T else 1})]
        hl = G(anim(fr), notched(x, 352, 160, 30, 4, PURPLE))
        add(base + hl + text(s_, x + 80 - tw(s_, 2) // 2, 360, 2, TXT))
        if i < 4:
            add(text(">", x + 169, 360, 2, GRAY))

    css = "".join(CSS)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" shape-rendering="crispEdges" role="img" '
            f'aria-label="Pixel-art animation: a developer briefs an orchestrator agent, sub-agents plan and build in parallel, the developer reviews, steers a fix, then approves and ships.">'
            f'<title>Agentic workflow, human in the loop</title><style>{css}</style>{"".join(body)}</svg>')


if __name__ == "__main__":
    svg = build()
    out = sys.argv[1]
    with open(out, "w", encoding="utf-8") as f:
        f.write(svg)
    print(out, len(svg) // 1024, "KB")
