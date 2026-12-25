"""Lid chart for the charging station 'the cupping set': print at 1:1 on the lid card holder.
Plate 426 x 306 (= insert, TBC against the real case). Page = plate + 10 mm for crop marks; 3 mm bleed."""
import sys, math, pathlib, html
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
from draw import Sheet, save

PW, PH = 426, 306                     # plate (TBC)
M, BLEED = 10, 3
POCKET = (57, 87); GAP = 10
INK = "#1d1c1a"; MUTE = "#6f6a62"; PURPLE = "#7a2fd0"; PURPLE_SOFT = "#efe4fb"; STONE = "#f4f1ea"
SERIF = "Iowan Old Style, Georgia, serif"; CJK = "PingFang SC, Hiragino Sans GB, Songti SC, serif"
STATIONS = {"A": [5, 6, 7, 8, 9, 10], "B": [11, 12, 13, 14, 15, 4]}

def T(s, x, y, txt, size, anchor="start", weight=400, col=INK, family=None, italic=False, ls=0):
    f = f' font-family="{family}"' if family else ""
    it = ' font-style="italic"' if italic else ""
    l = f' letter-spacing="{ls}"' if ls else ""
    s.add(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{col}"{f}{it}{l}>{html.escape(txt)}</text>')

def chart(station, cups):
    s = Sheet(PW + 2 * M, PH + 2 * M)
    o = s.o
    X = lambda x: M + x; Y = lambda y: M + y
    # background with bleed, crop marks
    s.rect(M - BLEED, M - BLEED, PW + 2 * BLEED, PH + 2 * BLEED, 0, "none", fill=STONE)
    for cx, cy in ((M, M), (M + PW, M), (M, M + PH), (M + PW, M + PH)):
        sx = -1 if cx == M else 1; sy = -1 if cy == M else 1
        s.line(cx + sx * 4, cy, cx + sx * 9, cy, 0.2, "#000"); s.line(cx, cy + sy * 4, cx, cy + sy * 9, 0.2, "#000")
    # ---- title ----
    T(s, X(22), Y(24), "THE CUPPING SET", 9.5, weight=700, ls=0.6)
    T(s, X(22), Y(32), f"Station {station} · cups {', '.join(map(str, cups))} · a chart of the current at rest", 3.6, col=MUTE, family=SERIF, italic=True)
    T(s, X(PW - 22), Y(22), "合", 11, "end", col=PURPLE, family=CJK)
    T(s, X(PW - 22), Y(30), "Circulation · Bin Youn · 2026", 2.8, "end", col=MUTE)
    # ---- the chart: five transport points ----
    top, y0, dy = 40, 58, 6.6
    ys = [y0 + k * dy for k in range(6)]
    cols = [("井", "WELL", "the charger, where the current rises", 52),
            ("滎", "SPRING", "six ports, one for each cup", 108),
            ("輸", "STREAM", "the cables, one stream each", 190),
            ("經", "RIVER", "the bay beneath the felt, where the slack rests", 292),
            ("合", "HAP", "the cup, where the current meets the hand", 380)]
    for hz, en, sub, cx in cols:
        T(s, X(cx), Y(top + 2), hz, 8, "middle", col=INK, family=CJK)
        T(s, X(cx), Y(top + 7.4), en, 2.6, "middle", weight=700, ls=0.5)
    for hz, en, sub, cx in cols:
        T(s, X(cx), Y(104.5), sub, 2.25, "middle", col=MUTE, family=SERIF, italic=True)
    # well: the charger as a source
    s.rect(X(36), Y(ys[0] - 5), 32, ys[-1] - ys[0] + 10, 0.45, INK, fill="#fff", rx=3)
    for k in range(4):
        r = 2.5 + k * 2.2
        s.circle(X(46), Y((ys[0] + ys[-1]) / 2), r, 0.2, PURPLE)
    s.circle(X(46), Y((ys[0] + ys[-1]) / 2), 1.2, 0.1, fill=PURPLE)
    # channels: spring dot -> stream (wave) -> river (gather) -> hap (fan out to cups)
    xr0, xr1, ymid = 268, 316, (ys[0] + ys[-1]) / 2
    for k, (yy, n) in enumerate(zip(ys, cups)):
        s.circle(X(68), Y(yy), 0.9, 0.1, fill=INK)                       # port
        s.circle(X(108), Y(yy), 1.6, 0.35, INK, fill=STONE)               # spring
        pts = []
        for i in range(0, 121):
            x = 110 + (xr0 - 110) * i / 120
            pts.append((X(x), Y(yy + 1.1 * math.sin(i / 120 * 2 * math.pi * 3 + k * 0.9))))
        s.line(X(68.9), Y(yy), X(106.4), Y(yy), 0.35, INK)
        s.poly(pts, 0.35, INK, closed=False)
        yr = ymid + (yy - ymid) * 0.22                                    # gathered in the river
        s.path(f"M{X(xr0)},{Y(yy)} C{X(xr0+16)},{Y(yy)} {X(xr0+8)},{Y(yr)} {X(xr0+24)},{Y(yr)} L{X(xr1-6)},{Y(yr)} "
               f"C{X(xr1+10)},{Y(yr)} {X(xr1+16)},{Y(yy)} {X(372)},{Y(yy)}", 0.35, INK)
        # hap: the cup, breathing
        s.circle(X(380), Y(yy), 3.0, 0, fill=PURPLE_SOFT)
        s.circle(X(380), Y(yy), 2.1, 0.35, INK, fill="#fff")
        T(s, X(386), Y(yy + 1.1), str(n), 3.0, weight=700)
    s.rect(X(xr0 + 20), Y(ymid - 4.6), xr1 - xr0 - 22, 9.2, 0.25, MUTE, fill="none", rx=4.6, dash="1 1")
    # breath annotation
    T(s, X(396), Y(ys[0] - 0.4), "rest:", 2.3, col=PURPLE, family=SERIF, italic=True)
    T(s, X(396), Y(ys[0] + 3.2), "one shared breath,", 2.3, col=PURPLE, family=SERIF, italic=True)
    T(s, X(396), Y(ys[0] + 6.8), "six a minute", 2.3, col=PURPLE, family=SERIF, italic=True)
    # ---- the six pockets (cut through) + numbers ----
    tot = 6 * POCKET[0] + 5 * GAP; x0 = (PW - tot) / 2; py = (PH - POCKET[1]) / 2
    for i, n in enumerate(cups):
        px = x0 + i * (POCKET[0] + GAP)
        s.rect(X(px), Y(py), POCKET[0], POCKET[1], 0.25, "#d0308a", fill="#fff", dash="2 1")
        s.path(f"M{X(px + POCKET[0]/2 - 10)},{Y(py + POCKET[1])} A10,10 0 0 0 {X(px + POCKET[0]/2 + 10)},{Y(py + POCKET[1])}", 0.25, "#d0308a", dash="2 1")
        T(s, X(px + POCKET[0] / 2), Y(py + POCKET[1] / 2), "cut", 2.2, "middle", col="#d0308a")
        T(s, X(px + POCKET[0] / 2), Y(py + POCKET[1] / 2 + 4), f"card for cup {n}", 2.2, "middle", col="#d0308a")
        T(s, X(px + POCKET[0] / 2), Y(py + POCKET[1] + 20), str(n), 8, "middle", weight=700)
    # ---- protocol + text ----
    by = py + POCKET[1] + 33
    T(s, X(22), Y(by), "PROTOCOL FOR RESTING THE CUPS", 3.2, weight=700, ls=0.5)
    steps = ["Return each cup to the well that carries its number, rim down.",
             "Leave the lid open. Resting, the cups breathe together, six breaths a minute.",
             "A lifted cup wakes at once. Set it back; within a minute it finds the others' breath.",
             "Never close the set while the current flows. Switch off at the strip first.",
             "Wipe the pads before the next hand."]
    for i, st in enumerate(steps):
        T(s, X(22), Y(by + 7 + i * 5.6), f"{i + 1}", 3.0, weight=700, col=PURPLE)
        T(s, X(28), Y(by + 7 + i * 5.6), st, 3.0, family=SERIF)
    tx = 232
    T(s, X(tx), Y(by), "WHAT YOU ARE SEEING", 3.2, weight=700, ls=0.5)
    para = ["In this set the cups are never simply switched off. Between hands they rest,",
            "and the rest is visible: a slow purple breath, the colour of the lake at rest,",
            "shared by every cup in the room. The current that rests them is drawn above",
            "as a channel of the body: it rises at the well, springs from six ports, runs",
            "as six streams, gathers as a river beneath the felt, and meets the hand at",
            "the cup, the Hap, the place where flows join."]
    for i, line in enumerate(para):
        T(s, X(tx), Y(by + 7 + i * 4.6), line, 2.9, family=SERIF, col=INK)
    T(s, X(PW - 22), Y(PH - 10), "Rest is a phase of circulation, not its absence.", 3.2, "end", col=PURPLE, family=SERIF, italic=True)
    # print notes outside the plate (in the margin)
    T(s, M, PH + 2 * M - 3, f"Lid chart, Station {station} · print 1:1 at {PW} × {PH} mm (TBC: = the lid card holder) on matte card, 3 mm bleed · magenta dashed = cut through (card pockets) · do not print magenta", 2.0, col="#000")
    return s

out = HERE / "Circulation_station_lid_chart_A_B_23Nov2026.pdf"
if __name__ == "__main__":
    save([chart("A", STATIONS["A"]), chart("B", STATIONS["B"])], out, "Lid chart", page=(PW + 2 * M, PH + 2 * M)); print(out)
