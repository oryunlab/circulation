"""Technical drawings: 3-cup charging module, printable on a 250 x 250 bed (2 x A3).
Model: ../station3/station3.py. Replaces the one-piece insert of CIRC-CS-01..03 (kept for tracking)."""
import sys, math, json, base64, html, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "station3" / "v1_triangle"))
from draw import *
from build123d import Face, Plane, Box, Location
import station3_v1_triangle as m

R, T, E = m.R, m.T, m.EDGE
WELLS, MIDS, FEET, ANG = m.WELLS, m.MIDS, m.FEET, m.ANG
plate = m.plate()
bb = plate.bounding_box(); YMID = (bb.min.Y + bb.max.Y) / 2

def face_path(fc, sx, sy, k, y0=0):
    d = []
    for w in [fc.outer_wire()] + list(fc.inner_wires()):
        ps = []
        for e in w.order_edges() if hasattr(w, "order_edges") else w.edges():
            n = 2 if "LINE" in str(e.geom_type) else 24
            seg = [e @ (i / n) for i in range(n + 1)]
            if ps and (seg[0] - ps[-1]).length > (seg[-1] - ps[-1]).length: seg = seg[::-1]
            ps += seg
        d.append("M" + " L".join(f"{sx + (p.Y - y0) * k:.3f},{sy - p.Z * k:.3f}" for p in ps) + "Z")
    return " ".join(d)

def outline(cx, cy, k=1, rot=0):
    """rounded-triangle outline of the plate, model (x, y) -> sheet; rot in deg."""
    pts = []
    for a, (wx, wy) in sorted(zip(ANG, WELLS), key=lambda t: (t[0] - 330) % 360):
        for i in range(25):
            t = math.radians(a - 60 + 120 * i / 24)
            x, y = wx + E * math.cos(t), wy + E * math.sin(t)
            rr = math.radians(rot); x, y = x * math.cos(rr) - y * math.sin(rr), x * math.sin(rr) + y * math.cos(rr)
            pts.append((cx + x * k, cy - (y - (YMID if rot == 0 else 0)) * k))
    return pts

sheets = []
def shelf(s, x, y, tx, ty, label, w, size=2.4):
    s.arrow(x, y, math.atan2(y - ty, x - tx)); s.line(x, y, tx, ty, THIN); s.line(tx - w, ty, tx, ty, THIN)
    s.text(tx - w, ty - 1, label, size)
# ===================== SHEET 1: plate + foot =====================
s = Sheet()
s.frame('Cup charging station, 3-cup module', "Plate + feet", "CIRC-CS3-01", "1:1 / 1:2 / 4:1", sheet="1/2",
        date="23 Nov 2026")
cx, cy = 125, 140
X = lambda x: cx + x
Y = lambda y: cy - (y - YMID)
s.view_title(18, 24, "PLATE, PLAN", "1:1 · top side up · print this side up, no supports · cup numbers for Station A, module 1")
s.poly(outline(cx, cy), LINE, fill="#fff")
s.poly(outline(cx, cy), HAIR, MUTE)  # same line; fillet edge shown below
for (wx, wy), a, n in zip(WELLS, ANG, (5, 6, 7)):
    s.circle(X(wx), Y(wy), m.WELL_D / 2, LINE, fill=FILL)
    s.circle(X(wx), Y(wy), 37, HAIR, "#3a6ec2", dash="2 1")
    ux, uy = math.cos(math.radians(a)), math.sin(math.radians(a)); vx, vy = -uy, ux; r0 = m.WELL_D / 2
    s.poly([(X(wx + ux * r0 + vx * 3), Y(wy + uy * r0 + vy * 3)), (X(wx + ux * r0 - vx * 3), Y(wy + uy * r0 - vy * 3)),
            (X(wx + ux * (r0 + 3)), Y(wy + uy * (r0 + 3)))], THIN, fill="#fff")
    s.centre(X(wx), Y(wy), 12)
    s.text(X(wx - ux * 18), Y(wy - uy * 18) + 2.5, str(n), 7, "middle", weight=700, col="#bbb")
for gx, gy in MIDS:
    s.circle(X(gx), Y(gy), m.GROM_D / 2, LINE, fill="#fff"); s.centre(X(gx), Y(gy), 9)
s.circle(X(0), Y(0), m.LIFT_D / 2, LINE, fill="#fff")
for fx, fy in FEET:
    s.circle(X(fx), Y(fy), m.FOOT_D / 2, HAIR, MUTE, dash="1.5 1"); s.circle(X(fx), Y(fy), (m.PEG_D + m.PEG_CLEAR) / 2, THIN, MUTE, dash="1 0.8")
# section line A-A on x = 0
s.line(X(0), Y(bb.max.Y) - 6, X(0), Y(bb.min.Y) + 6, THIN, CUT, "6 1.5 1 1.5")
for yy in (Y(bb.max.Y) - 6, Y(bb.min.Y) + 6):
    s.line(X(0), yy, X(-7), yy, 0.4, CUT); s.arrow(X(-8), yy, 180, 2)
    s.text(X(-11), yy + 1, "A", 3, "middle", weight=700, col=CUT)
# dims
s.hdim(X(bb.min.X), X(bb.max.X), Y(bb.min.Y), Y(bb.min.Y) + 9, f"{bb.size.X:.0f}")
s.vdim(X(bb.max.X), Y(bb.max.Y), Y(bb.min.Y), X(bb.max.X) + 8, f"{bb.size.Y:.1f}")
s.dim((X(WELLS[1][0]), Y(WELLS[1][1])), (X(WELLS[2][0]), Y(WELLS[2][1])), -14, f"{m.S} pitch")
s.diam(X(WELLS[0][0]), Y(WELLS[0][1]), m.WELL_D / 2, 35, f"3× Ø{m.WELL_D} well, {m.WELL_DEPTH} deep", out=10)
s.leader(X(MIDS[1][0]) + 3, Y(MIDS[1][1]) - 3, X(bb.max.X) + 2, Y(bb.max.Y) + 2, f"3× Ø{m.GROM_D} through, for the rubber grommets", size=2.4)
shelf(s, X(0) - 4, Y(0) - 9, 70, 62, f"Ø{m.LIFT_D} finger hole, through", 50)
shelf(s, X(0) - 2, Y(R + m.WELL_D / 2 + 1.5), 72, 54, "V-notch 6 × 3, toward the person (×3)", 50)
shelf(s, X(FEET[2][0]) - 6, Y(FEET[2][1]) - 6, 62, 76, f"under: 3× Ø{m.PEG_D + m.PEG_CLEAR:.1f} × {m.PEG_H + 0.5:.1f} deep peg hole", 46)
s.text(16, 80, f"(dashed), R{m.FOOT_R} from centre; foot Ø{m.FOOT_D} outline", 2.2, col=MUTE)
s.text(16, 46, f"Well centres on R{R:.1f} (equilateral, {m.S} sides).", 2.2, col=MUTE)
s.text(16, 86, "Blue dash = cup lip Ø74.", 2.2, col="#3a6ec2")

# ---- section A-A 1:2 ----
k = 0.5; ox, oy = 300, 78
s.view_title(250, 24, "SECTION A–A", "1:2 · with foot and cup (phantom)")
sec = plate.intersect(Face.make_rect(600, 600, Plane.YZ))
for i, fc in enumerate(sec.faces()):
    s.hatch(face_path(fc, ox, oy, k), f"secA{i}", 0.9)
fy0 = m.FEET[0][1]
s.rect(ox + (fy0 - m.FOOT_D / 2) * k, oy, m.FOOT_D * k, m.FOOT_H * k, THIN)
s.rect(ox + (fy0 - m.PEG_D / 2) * k, oy - m.PEG_H * k, m.PEG_D * k, m.PEG_H * k, HAIR, dash="1 0.6")
s.line(ox - 90 * k, oy + m.FOOT_H * k, ox + 118 * k, oy + m.FOOT_H * k, HAIR, MUTE)
s.text(ox + 118 * k, oy + m.FOOT_H * k - 1, "table / case floor", 2.1, "end", col=MUTE)
zc = T - m.WELL_DEPTH; wy = WELLS[0][1]
s.rect(ox + (wy - 37) * k, oy - (zc + 72) * k, 74 * k, 72 * k, HAIR, "#3a6ec2", dash="2 1", rx=8)
s.text(ox + wy * k, oy - (zc + 40) * k, "cup", 2.2, "middle", col="#3a6ec2")
s.vdim(ox + bb.max.Y * k, oy - T * k, oy + m.FOOT_H * k, ox + bb.max.Y * k + 6, f"{T + m.FOOT_H:.0f}")
s.text(ox + wy * k, oy + 7, "well 5", 2.1, "middle", col=MUTE)
s.text(ox, oy + 7, "lift hole", 2.1, "middle", col=MUTE)
s.text(ox + MIDS[0][1] * k, oy - 7, "grommet", 2.1, "middle", col=MUTE)
s.text(ox + fy0 * k - 7, oy + 10, "foot", 2.1, "end", col=MUTE)

# ---- detail D 4:1: rim at well 5 ----
k4 = 4; y0 = 86; dx0, dy0 = 262, 172
s.view_title(250, 112, "DETAIL D", "4:1 · rim of well 5, on line A–A")
crop = plate.intersect(Location((0, (y0 + 113) / 2, 4)) * Box(4, 113 - y0, 20))
for i, fc in enumerate(crop.intersect(Face.make_rect(600, 600, Plane.YZ)).faces()):
    s.hatch(face_path(fc, dx0, dy0, k4, y0), f"detD{i}", 2.0)
Dx = lambda y: dx0 + (y - y0) * k4; Dz = lambda z: dy0 - z * k4
s.poly([(Dx(wy + 29), Dz(zc + 7)), (Dx(wy + 29), Dz(zc)), (Dx(wy + 37), Dz(zc)), (Dx(wy + 37), Dz(zc + 7))], HAIR, "#3a6ec2", closed=False, dash="2 1")
s.text(Dx(wy + 33), Dz(zc + 8.2), "cup lip", 2.1, "middle", col="#3a6ec2")
s.vdim(Dx(bb.max.Y), Dz(T), Dz(0), Dx(bb.max.Y) + 7, f"{T}")
s.vdim(Dx(y0), Dz(T), Dz(zc), Dx(y0) - 5, f"{m.WELL_DEPTH}")
s.hdim(Dx(wy + m.WELL_D / 2), Dx(bb.max.Y), Dz(0), Dz(0) + 7, f"{bb.max.Y - wy - m.WELL_D / 2:.0f}")
s.hdim(Dx(wy + 37), Dx(wy + m.WELL_D / 2), Dz(T), Dz(T) - 14, "1 gap")
s.text(Dx(y0) + 2, Dz(0) + 14, f"Top edge R{m.TOP_FILLET:.0f}, bottom chamfer 0.6. Notch (3 deep) cuts this rim on the person side.", 2.1, col=MUTE)

# ---- foot 1:1 ----
fx0, fy0_ = 256, 208
s.view_title(250, 196, "FOOT ×3", "1:1 · print upright")
s.rect(fx0, fy0_ + m.PEG_H, m.FOOT_D, m.FOOT_H, LINE, fill=FILL)
s.rect(fx0 + (m.FOOT_D - m.PEG_D) / 2, fy0_, m.PEG_D, m.PEG_H, LINE, fill=FILL)
s.hdim(fx0, fx0 + m.FOOT_D, fy0_ + m.PEG_H + m.FOOT_H, fy0_ + m.PEG_H + m.FOOT_H + 6, f"Ø{m.FOOT_D}")
s.vdim(fx0 + m.FOOT_D, fy0_ + m.PEG_H, fy0_ + m.PEG_H + m.FOOT_H, fx0 + m.FOOT_D + 6, f"{m.FOOT_H}")
s.text(fx0 + m.FOOT_D / 2 + 6, fy0_ + 3, f"peg Ø{m.PEG_D} × {m.PEG_H}", 2.2)

# ---- notes ----
s.lines(300, 196, [
    "**NOTES",
    "1  Fits a 250 × 250 bed: plate 208 × 194 × 8.",
    "2  PETG (or PLA), 0.2 layer, 3 walls, 15 % infill,",
    "   dark colour. Plate top up; feet upright.",
    "3  Peg holes have 0.4 clearance: press fit, a drop",
    "   of glue if loose. Feet make the 32 cable space.",
    "4  Wells Ø76 = cup lip Ø74 + 1 per side, as the",
    "   cup rest CIRC-CR-01. Print the plate first and",
    "   check one cup before printing the rest.",
    "5  Rubber grommets (purchase item 4) press into",
    "   the Ø14 holes.",
    "6  Two modules side by side = 416 × 194, fits the",
    "   case insert area 426 × 306 (TBC). See CS3-02.",
], size=2.3, lh=1.42)
sheets.append(s)

# ===================== SHEET 2: how it works =====================
s = Sheet()
s.frame('Cup charging station, 3-cup module', "How the parts work together", "CIRC-CS3-02", "not to scale / 1:5", sheet="2/2")
def img(path, x, y, w, h):
    s.image(x, y, w, h, "data:image/png;base64," + base64.b64encode((HERE / path).read_bytes()).decode())
def halo(x, y, txt, size=2.45, anchor="start"):
    s.add(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" text-anchor="{anchor}" font-weight="600" stroke="#fff" stroke-width="1.1" paint-order="stroke" fill="#111">{html.escape(txt)}</text>')
def call(ax, ay, lx, ly, tag, txt, filled=True, side=1):
    s.line(ax, ay, lx, ly, 0.3, "#111"); s.circle(ax, ay, 0.7, 0.1, fill="#111")
    s.circle(lx, ly, 3.0, 0.35, fill="#111" if filled else "#fff")
    s.text(lx, ly + 1.05, tag, 2.9, "middle", weight=700, col="#fff" if filled else "#111")
    halo(lx + side * 4.4, ly + 0.95, txt, 2.45, "start" if side > 0 else "end")
U = json.load(open(HERE / "cs3_use.json"))
ux, uy, uw, uh = 12, 26, 262, 262 * 1300 / 2000
u = lambda k_: (ux + U[k_][0] * uw, uy + U[k_][1] * uh)
s.view_title(18, 24, "IN USE", "three cups on charge · charger beside the module in its tray · one switch on the power strip")
img("cs3_use.png", ux, uy, uw, uh)
call(*u("plate"), 30, 140, "A", "printed plate, 3 numbered wells", False)
call(*u("foot"), 60, 160, "B", "3 feet: 32 mm space for the cables", False)
call(*u("grom"), 100, 40, "4", "rubber grommet: cable goes down here", True, -1)
call(*u("label"), 70, 48, "6", "number label on each cable (cup 5 = cable 5)", True, -1)
call(*u("cable"), 165, 72, "2", "3 USB-A → USB-C cables, under the plate", True)
call(*u("charger"), 230, 100, "1", "6-port charger (3 ports spare)", True)
call(*u("tray"), 250, 120, "C", "vented tray (CIRC-CS-02)", False)
call(*u("strip"), 150, 185, "3", "power strip: switch + breaker", True, -1)
for n in (5, 6, 7):
    x_, y_ = u("n%d" % n); halo(x_, y_ + 1, str(n), 3.4, "middle")

# power flow
fy = 214
s.text(18, fy - 7, "WHERE THE POWER GOES", 3.2, weight=700)
boxes = [("wall socket", None, "230 V"), ("power strip", "3", "switch + breaker"), ("charger", "1", "5 V, 6 ports"),
         ("3 cables", "2", "numbered"), ("grommets", "4", "down through the plate"), ("3 cups", None, "into the top")]
bw_, bh_ = 33, 11
for i, (name, tag, sub) in enumerate(boxes):
    x = 18 + i * (bw_ + 9)
    s.rect(x, fy, bw_, bh_, 0.4, fill="#f4f2ee", rx=1.5)
    s.text(x + bw_ / 2, fy + 4.6, name, 2.6, "middle", weight=700); s.text(x + bw_ / 2, fy + 8.6, sub, 2.0, "middle", col=MUTE)
    if tag:
        s.circle(x + 2.5, fy, 2.4, 0.3, fill="#111"); s.text(x + 2.5, fy + 0.9, tag, 2.4, "middle", weight=700, col="#fff")
    if i < len(boxes) - 1:
        s.line(x + bw_ + 1, fy + bh_ / 2, x + bw_ + 7.5, fy + bh_ / 2, 0.5); s.arrow(x + bw_ + 8, fy + bh_ / 2, 0, 2)
s.lines(18, 238, [
    "**FOR ONE 3-CUP STATION:  A plate ×1 + B feet ×3 (print, CS3-01) · C tray ×1 (print, CS-02) · 1 charger ×1 · 2 cables ×3 · 3 power strip ×1 · 4 grommets ×3 · 6 labels",
    "One 6-port charger can feed two modules (6 cups). Velcro ties (5) and the USB tester (7) as on the purchase sheet.",
], size=2.3, lh=1.45)

# steps
s.lines(284, 30, [
    "**SET-UP (5 min)",
    "1  Feet into the plate. Plate on the table or in the case.",
    "2  Charger in its tray beside the module, never covered.",
    "3  Each cable up through its grommet, plug into the cup",
    "   top. Labels match: cable 5 → cup 5.",
    "4  Charger → power strip → wall. Red switch ON.",
    "5  Cups in their wells, notch toward the person.",
    "6  First time only: USB tester on one cable, about",
    "   4.8 V; after 30 min the charger is warm, not hot.",
    "",
    "**PACK-UP",
    "1  Switch OFF. Unplug the strip from the wall.",
    "2  Unplug the cups. Leave the cables in the grommets,",
    "   slack tied with velcro under the plate.",
    "",
    "**NEVER charge with the charger shut inside a case.",
], size=2.35, lh=1.42)

# scaling 1:5
k5 = 0.2; cx5, cy5 = 340, 175
s.view_title(284, 132, "LATER: 6 CUPS IN THE CASE", "1:5 · plan · two modules, the second turned 180°")
s.rect(cx5 - 215 * k5, cy5 - 155 * k5, 430 * k5, 310 * k5, THIN, MUTE, dash="3 1.5")
s.text(cx5 + 215 * k5, cy5 - 155 * k5 - 1.5, "case inside 430 × 310 (TBC)", 2.0, "end", col=MUTE)
for sx_, rot, nums in ((-104, 0, (5, 6, 7)), (104, 180, (8, 9, 10))):
    s.poly(outline(cx5 + sx_ * k5, cy5 + (YMID if rot == 0 else -YMID) * k5 * 0, k5, rot) if False else
           [(cx5 + sx_ * k5 + (px - cx5) , py) for px, py in outline(cx5, cy5 - (YMID * k5 if rot == 0 else -YMID * k5), k5, rot)], LINE, fill="#fff")
    for (wx, wy), n in zip(WELLS, nums):
        rr = math.radians(rot); x, y = wx * math.cos(rr) - wy * math.sin(rr), wx * math.sin(rr) + wy * math.cos(rr)
        y -= YMID if rot == 0 else -YMID
        s.circle(cx5 + sx_ * k5 + x * k5, cy5 - y * k5, 38 * k5, THIN, fill=FILL)
        s.text(cx5 + sx_ * k5 + x * k5, cy5 - y * k5 + 1, str(n), 2.6, "middle", weight=700)
s.hdim(cx5 - 208 * k5, cx5 + 208 * k5, cy5 + 155 * k5, cy5 + 155 * k5 + 6, "416")
s.text(284, cy5 + 155 * k5 + 14, "Station A: cups 5–10 · Station B: 11–15 + 4. Print one module and test first.", 2.2, col=MUTE)
sheets.append(s)

out = HERE / "Circulation_charging_station_3cup_drawings_CIRC-CS3-01-02_23Nov2026.pdf"
if __name__ == "__main__":
    save(sheets, out, "Charging station 3-cup CIRC-CS3"); print(out)
