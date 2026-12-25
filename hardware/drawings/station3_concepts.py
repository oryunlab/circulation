"""Concept options for the 3-cup module form (top views, 1:2). Not production drawings."""
import sys, math, pathlib
HERE = pathlib.Path(__file__).parent; sys.path.insert(0, str(HERE))
from draw import *
GLOW = "#7a3cff"; WELLF = "#e8e4dc"
s = Sheet()
s.text(18, 22, "3-cup charging module: three directions for the form", 5, weight=700)
s.text(18, 29, "Top views 1:2 · each fits the 250 × 250 bed (grey square) · purple = glow channel (the same glow mix as the cup rest ring) · ● = cable down", 2.6, col=MUTE)
k = 0.5
def bed(cx, cy):
    s.rect(cx - 125 * k, cy - 125 * k, 250 * k, 250 * k, HAIR, "#bbb", dash="2 1.5")
def well(cx, cy, x, y, n):
    X, Y = cx + x * k, cy - y * k
    s.circle(X, Y, 45 * k, 1.6, GLOW); s.circle(X, Y, 38 * k, LINE, fill=WELLF)
    s.text(X, Y + 1.5, str(n), 4, "middle", weight=700, col="#999")
def arrow_on(cx, cy, r, ang):
    a = math.radians(ang); X, Y = cx + r * k * math.cos(a), cy - r * k * math.sin(a)
    s.arrow(X, Y, -a + math.pi / 2 + math.pi, 2.4)
cols = [(75, "A  CIRCUIT", "one closed loop through the three cups",
         ["A ring of glow joins the three cups into one", "circuit, like qi moving round a meridian loop.",
          "The cables drop through the centre (the source)", "and the light seems to leave from there.", "Disc Ø230 · well circle R62"]),
        (210, "B  STREAM", "one channel from source to sea",
         ["The five transport points as one line: a source", "(井 well) where the cables come in, then it weaves", "past each cup, in and out, and ends in a",
          "pool (合 Hap). It runs corner to corner on the bed,", "so the direction of flow is visible. 242 × 242 diagonal"]),
        (345, "C  RIPPLE", "the lake, with three marks in it",
         ["The same language as the lake centre: concentric", "ripples spread from the middle, and each cup", "sits in its own glow mark (as the cup rest).",
          "Calm, round, at rest.", "Disc Ø240 · ripple rings R18 and R113"])]
cy = 110
for cx, t, sub, body, dims in [(c[0], c[1], c[2], c[3], None) for c in cols]:
    bed(cx, cy)
for cx, t, sub, body in [(c[0], c[1], c[2], c[3]) for c in cols]:
    s.text(cx - 62, 182, t, 3.6, weight=700); s.text(cx - 62, 187.5, sub, 2.5, col=MUTE)
    s.lines(cx - 62, 196, body, size=2.4, lh=1.45)
# A circuit
cx = 75; R = 62
s.circle(cx, cy, 115 * k, LINE, fill="#2a2a2e")
s.circle(cx, cy, R * k, 1.6, GLOW)
for i, a in enumerate((90, 210, 330)):
    well(cx, cy, R * math.cos(math.radians(a)), R * math.sin(math.radians(a)), (5, 6, 7)[i])
for a in (30, 150, 270): arrow_on(cx, cy, R, a)
s.circle(cx, cy, 6 * k, 0.4, fill="#fff"); s.circle(cx, cy, 13 * k, 1.2, GLOW)
# B stream: diagonal, three cups on one line, the channel weaves between them
cx = 210
c45 = math.sqrt(0.5)
def UV(u, v): return (cx + (u - v) * c45 * k, cy - (u + v) * c45 * k)
def catmull(P, n=12):
    out = []
    P = [P[0]] + P + [P[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for j in range(n):
            tt = j / n
            out.append(tuple(0.5 * (2 * p1[d] + (-p0[d] + p2[d]) * tt + (2 * p0[d] - 5 * p1[d] + 4 * p2[d] - p3[d]) * tt * tt + (-p0[d] + 3 * p1[d] - 3 * p2[d] + p3[d]) * tt ** 3) for d in (0, 1)))
    out.append(P[-2]); return out
cap = [(-100 + 50 * math.cos(math.radians(a)), 50 * math.sin(math.radians(a))) for a in range(90, 271, 6)] + \
      [(100 + 50 * math.cos(math.radians(a)), 50 * math.sin(math.radians(a))) for a in range(-90, 91, 6)]
shapes = [("poly", [UV(*q) for q in cap])] + [("circ", UV(-100, 54), 12 * k), ("circ", UV(100, 54), 12 * k)]
for pass_ in (0, 1):
    for sh in shapes:
        sw, col = (LINE, INK) if pass_ == 0 else (0, "none")
        if sh[0] == "poly": s.poly(sh[1], sw if pass_ == 0 else 0.01, col if pass_ == 0 else "#2a2a2e", fill="#2a2a2e")
        else: s.circle(*sh[1], sh[2], sw if pass_ == 0 else 0.01, col if pass_ == 0 else "#2a2a2e", fill="#2a2a2e")
ch = catmull([(-100, 54), (-82, 51), (-62, 32), (-50, 0), (-35, -35), (0, -50), (35, -35), (50, 0), (62, 32), (82, 51), (100, 54)])
s.poly([UV(*q) for q in ch], 1.6, GLOW, closed=False)
for (u, v), n in zip(((-100, 0), (0, 0), (100, 0)), (5, 6, 7)):
    X, Y = UV(u, v); well(cx, cy, (X - cx) / k, (cy - Y) / k, n)
X, Y = UV(-100, 54); s.circle(X, Y, 6 * k, 0.4, fill="#fff"); s.text(X + 2, Y - 6, "井 source", 2.4, "middle", weight=600)
X, Y = UV(100, 54); s.circle(X, Y, 8 * k, 1.6, GLOW, fill="#3b2366"); s.text(X - 9, Y + 1, "合 pool", 2.4, "end", weight=600)
# C ripple
cx = 345
s.circle(cx, cy, 120 * k, LINE, fill="#2a2a2e")
for r in (113, 18): s.circle(cx, cy, r * k, 0.9, GLOW)
for i, a in enumerate((90, 210, 330)):
    well(cx, cy, 62 * math.cos(math.radians(a)), 62 * math.sin(math.radians(a)), (5, 6, 7)[i])
s.circle(cx, cy, 6 * k, 0.4, fill="#fff")
s.text(18, 250, "All three keep: wells Ø76 (cup lip Ø74), 32 mm cable space under, cables through grommets, one plate per 3 cups, two plates per case.", 2.5, col=MUTE)
s.text(18, 256, "The glow channel is printed as a groove and filled with the glow mix tested on the cup rest coupon; it charges in light, like the cups charge on power.", 2.5, col=MUTE)
save([s], HERE / "station3_concepts.pdf", "3-cup module concepts", page=(420, 270))
