"""Technical drawings: 3-cup charging module v2 "Circuit", printable on a 250 x 250 bed (2 x A3). Rev A (triangle): station3_drawing_v1_triangle.py.
Model: ../station3/station3.py. Replaces the one-piece insert of CIRC-CS-01..03 (kept for tracking)."""
import sys, math, json, base64, html, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "station3"))
from draw import *
from build123d import Face, Plane, Box, Location
import station3 as m

T = m.T; R = m.WELL_R; D = m.D
WELLS, FEET, ANG = m.WELLS, m.FEET, m.ANG
plate = m.plate(); glow = m.glow_fill()
from build123d import Plane as _P
PURPLE = "#7a3cff"; PURPLE_F = "#d9c8ff"

def wire_pts(w, n=24):
    ps = []
    for e in (w.order_edges() if hasattr(w, "order_edges") else w.edges()):
        k_ = 2 if "LINE" in str(e.geom_type) else max(n, int(e.length / 1.2))
        seg = [e @ (i / k_) for i in range(k_ + 1)]
        if ps and (seg[0] - ps[-1]).length > (seg[-1] - ps[-1]).length: seg = seg[::-1]
        ps += seg
    return ps

def plan_path(fc, sx, sy, k, inner=True):
    ws = [fc.outer_wire()] + (list(fc.inner_wires()) if inner else [])
    return " ".join("M" + " L".join(f"{sx + p.X * k:.3f},{sy - p.Y * k:.3f}" for p in wire_pts(w)) + "Z" for w in ws)

def face_path(fc, sx, sy, k, y0=0):
    return " ".join("M" + " L".join(f"{sx + (p.Y - y0) * k:.3f},{sy - p.Z * k:.3f}" for p in wire_pts(w)) + "Z"
                    for w in [fc.outer_wire()] + list(fc.inner_wires()))

TOPCUT = plate.intersect(Face.make_rect(600, 600, Plane.XY.offset(T - 0.3)))
GLOWCUT = glow.intersect(Face.make_rect(600, 600, Plane.XY.offset(T - 1)))
MIDCUT = plate.intersect(Face.make_rect(600, 600, Plane.XY.offset(3)))
sheets = []
def shelf(s, x, y, tx, ty, label, w, size=2.4):
    s.arrow(x, y, math.atan2(y - ty, x - tx)); s.line(x, y, tx, ty, THIN); s.line(tx - w, ty, tx, ty, THIN)
    s.text(tx - w, ty - 1, label, size)

# ===================== SHEET 1: plate + foot =====================
s = Sheet()
s.frame('Cup charging station, 3-cup module "Circuit"', "Plate + feet", "CIRC-CS3-01", "1:1 / 1:2 / 3:1", sheet="1/2", rev="B")
cx, cy = 125, 140
X = lambda x: cx + x
Y = lambda y: cy - y
s.view_title(18, 24, "PLATE, PLAN", "1:1 · top side up · print this side up, no supports · cup numbers for Station A, module 1")
for fc in TOPCUT.faces():
    s.path(plan_path(fc, cx, cy, 1), LINE, fill="#fff")
for fc in GLOWCUT.faces():
    s.path(plan_path(fc, cx, cy, 1), THIN, PURPLE, fill=PURPLE_F)
for (wx, wy), n in zip(WELLS, (5, 6, 7)):
    s.circle(X(wx), Y(wy), m.WELL_D / 2, THIN, fill=FILL)
    s.circle(X(wx), Y(wy), 37, HAIR, "#3a6ec2", dash="2 1")
    s.centre(X(wx), Y(wy), 12)
    s.text(X(wx), Y(wy) + 12, str(n), 7, "middle", weight=700, col="#bbb")
s.circle(X(0), Y(0), R, HAIR, MUTE, dash="4 1 1 1")
for fx, fy in FEET:
    s.circle(X(fx), Y(fy), m.FOOT_D / 2, HAIR, MUTE, dash="1.5 1"); s.circle(X(fx), Y(fy), (m.PEG_D + m.PEG_CLEAR) / 2, THIN, MUTE, dash="1 0.8")
s.line(X(0), Y(D / 2) - 6, X(0), Y(-D / 2) + 6, THIN, CUT, "6 1.5 1 1.5")
for yy in (Y(D / 2) - 6, Y(-D / 2) + 6):
    s.line(X(0), yy, X(-7), yy, 0.4, CUT); s.arrow(X(-8), yy, 180, 2)
    s.text(X(-11), yy + 1, "A", 3, "middle", weight=700, col=CUT)
s.hdim(X(-D / 2), X(D / 2), Y(-D / 2), Y(-D / 2) + 9, f"Ø{D}")
s.dim((X(WELLS[1][0]), Y(WELLS[1][1])), (X(WELLS[2][0]), Y(WELLS[2][1])), -16, f"{m.S:.1f} pitch")
a_ = math.radians(200); shelf(s, X(WELLS[0][0] + 38 * math.cos(a_)), Y(WELLS[0][1] + 38 * math.sin(a_)), 76, 56, f"3× Ø{m.WELL_D} well, {m.WELL_DEPTH} deep", 52)
shelf(s, X(0) - 6, Y(0) - 6, 76, 48, f"Ø{m.HOLE_D} cable hole, edges R{m.HOLE_FILLET}", 52)
s.text(16, 40, f"Well centres on R{R} (dash-dot), 120° apart.", 2.2, col=MUTE)
a_ = math.radians(40); s.leader(X(WELLS[0][0] + 42.5 * math.cos(a_)), Y(WELLS[0][1] + 42.5 * math.sin(a_)), 178, 44, "glow loop 5 × 2.5 deep", size=2.4)
s.text(187, 48.5, "see note 3", 2.2, col=MUTE)
shelf(s, X(FEET[0][0]) - 6, Y(FEET[0][1]) + 6, 72, 232, f"under: 3× Ø{m.PEG_D + m.PEG_CLEAR:.1f} × {m.PEG_H + 0.5:.1f} peg hole", 52)
s.text(20, 236, f"(dashed), on R{m.FOOT_R} between the cups", 2.2, col=MUTE)
s.text(232, 234, "Blue dash = cup lip Ø74.", 2.2, "end", col="#3a6ec2")
s.text(232, 238, "Purple = glow fill.", 2.2, "end", col=PURPLE)

# ---- section A-A 1:2 ----
k = 0.5; ox, oy = 305, 78
s.view_title(250, 24, "SECTION A–A", "1:2 · with foot and cup (phantom)")
for i, fc in enumerate(plate.intersect(Face.make_rect(600, 600, Plane.YZ)).faces()):
    s.hatch(face_path(fc, ox, oy, k), f"secA{i}", 0.9)
for i, fc in enumerate(glow.intersect(Face.make_rect(600, 600, Plane.YZ)).faces()):
    s.path(face_path(fc, ox, oy, k), HAIR, PURPLE, fill=PURPLE_F)
fy0 = -m.FOOT_R
s.rect(ox + (fy0 - m.FOOT_D / 2) * k, oy, m.FOOT_D * k, m.FOOT_H * k, THIN)
s.rect(ox + (fy0 - m.PEG_D / 2) * k, oy - m.PEG_H * k, m.PEG_D * k, m.PEG_H * k, HAIR, dash="1 0.6")
s.line(ox - 110 * k, oy + m.FOOT_H * k, ox + 110 * k, oy + m.FOOT_H * k, HAIR, MUTE)
s.text(ox + 110 * k, oy + m.FOOT_H * k - 1, "table / case floor", 2.1, "end", col=MUTE)
zc = T - m.WELL_DEPTH; wy = WELLS[0][1]
s.rect(ox + (wy - 37) * k, oy - (zc + 72) * k, 74 * k, 72 * k, HAIR, "#3a6ec2", dash="2 1", rx=8)
s.text(ox + wy * k, oy - (zc + 40) * k, "cup 5", 2.2, "middle", col="#3a6ec2")
s.vdim(ox + D / 2 * k, oy - T * k, oy + m.FOOT_H * k, ox + D / 2 * k + 6, f"{T + m.FOOT_H:.0f}")
s.text(ox + wy * k, oy + 7, "well 5", 2.1, "middle", col=MUTE)
s.text(ox, oy + 7, "cable hole", 2.1, "middle", col=MUTE)
s.text(ox - R * k, oy - 6, "loop", 2.1, "middle", col=PURPLE)
s.text(ox + fy0 * k - 7, oy + 10, "foot", 2.1, "end", col=MUTE)

# ---- details 3:1 ----
k3 = 3
def detail(title, sub, y0, y1, dx0, dy0, cid):
    s.view_title(dx0 - 8, 108, title, sub)
    crop = plate.intersect(Location((0, (y0 + y1) / 2, 4)) * Box(4, y1 - y0, 20))
    for i, fc in enumerate(crop.intersect(Face.make_rect(600, 600, Plane.YZ)).faces()):
        s.hatch(face_path(fc, dx0, dy0, k3, y0), f"{cid}{i}", 1.6)
    gc = glow.intersect(Location((0, (y0 + y1) / 2, 4)) * Box(4, y1 - y0, 20))
    for fc in gc.intersect(Face.make_rect(600, 600, Plane.YZ)).faces():
        s.path(face_path(fc, dx0, dy0, k3, y0), HAIR, PURPLE, fill=PURPLE_F)
    return (lambda y: dx0 + (y - y0) * k3), (lambda z: dy0 - z * k3)
Dx, Dz = detail("DETAIL D", "3:1 · rim of well 5", 80, 105, 258, 150, "dd")
s.poly([(Dx(wy + 29), Dz(zc + 7)), (Dx(wy + 29), Dz(zc)), (Dx(wy + 37), Dz(zc)), (Dx(wy + 37), Dz(zc + 7))], HAIR, "#3a6ec2", closed=False, dash="2 1")
s.vdim(Dx(80), Dz(T), Dz(zc), Dx(80) - 4, f"{m.WELL_DEPTH}")
s.vdim(Dx(D / 2), Dz(T), Dz(0), Dx(D / 2) + 5, f"{T}")
s.hdim(Dx(wy + 38), Dx(wy + 40), Dz(0), Dz(0) + 6, "2")
s.hdim(Dx(wy + 40), Dx(wy + 45), Dz(0), Dz(0) + 12, "5")
s.hdim(Dx(wy + 45), Dx(D / 2), Dz(0), Dz(0) + 6, f"{D / 2 - wy - 45:.0f}")
Ex, Ez = detail("DETAIL E", "3:1 · loop between cups 6 and 7", -64, -44, 350, 150, "de")
s.hdim(Ex(-R - 2.5), Ex(-R + 2.5), Ez(0), Ez(0) + 6, "5")
s.vdim(Ex(-64), Ez(T), Ez(T - m.LOOP_DEPTH), Ex(-64) - 4, f"{m.LOOP_DEPTH}")
s.text(258, 172, f"Top edge R{m.TOP_FILLET:.0f}, bottom chamfer 0.6. Wall well–ring 2: print with 0.4 nozzle, 2+ perimeters.", 2.1, col=MUTE)

# ---- foot 1:1 ----
fx0, fy0_ = 256, 208
s.view_title(250, 196, "FOOT ×3", "1:1 · print upright")
s.rect(fx0, fy0_ + m.PEG_H, m.FOOT_D, m.FOOT_H, LINE, fill=FILL)
s.rect(fx0 + (m.FOOT_D - m.PEG_D) / 2, fy0_, m.PEG_D, m.PEG_H, LINE, fill=FILL)
s.hdim(fx0, fx0 + m.FOOT_D, fy0_ + m.PEG_H + m.FOOT_H, fy0_ + m.PEG_H + m.FOOT_H + 6, f"Ø{m.FOOT_D}")
s.vdim(fx0 + m.FOOT_D, fy0_ + m.PEG_H, fy0_ + m.PEG_H + m.FOOT_H, fx0 + m.FOOT_D + 6, f"{m.FOOT_H}")
s.text(fx0 + m.FOOT_D / 2 + 6, fy0_ + 3, f"peg Ø{m.PEG_D} × {m.PEG_H}", 2.2)

s.lines(300, 178, [
    "**NOTES",
    "1  Fits a 250 × 250 bed: plate Ø208 × 8.",
    "2  PETG (or PLA), 0.2 layer, 3 walls, 15 % infill,",
    "   dark colour. Plate top up; feet upright.",
    f"3  Glow loop: about {glow.volume/1000:.0f} ml of the glow mix tested on",
    "   the cup rest coupon. Pour level, scrape flush, cure.",
    f"   Round each cup Ø{m.RING_ID}–{m.RING_OD}; between cups on R{R};",
    f"   joins rounded R{m.LOOP_ROUND}. One closed line.",
    "4  Wells Ø76 = cup lip Ø74 + 1 per side (as CIRC-CR-01).",
    "   Print the plate first; check one cup.",
    "5  Peg holes 0.4 clearance: press fit, glue if loose.",
    "   Feet make the 32 cable space.",
    "6  Cables come up through the centre hole (the",
    "   source) to each cup top. No grommets needed.",
    "7  Two plates side by side = 416, fits the case insert",
    "   area 426 × 306 (TBC). Rev A (triangle) superseded.",
], size=2.3, lh=1.42)
sheets.append(s)

# ===================== SHEET 2: how it works =====================
s = Sheet()
s.frame('Cup charging station, 3-cup module "Circuit"', "How the parts work together", "CIRC-CS3-02", "not to scale / 1:5", sheet="2/2", rev="B")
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
call(*u("plate"), 25, 112, "A", "printed plate Ø208, 3 numbered wells", False)
call(*u("glow"), 118, 130, "D", "glow loop: one channel round all three cups", False)
call(*u("foot"), 40, 152, "B", "3 feet: 32 mm space for the cables", False)
call(*u("grom"), 100, 40, "E", "centre hole: the cables rise here (the source)", False, -1)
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
         ("3 cables", "2", "numbered"), ("centre hole", None, "the source"), ("3 cups", None, "into the top")]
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
    "**FOR ONE 3-CUP STATION:  A plate ×1 + B feet ×3 (print, CS3-01) · D glow mix ~6 ml · C tray ×1 (print, CS-02) · 1 charger ×1 · 2 cables ×3 · 3 power strip ×1 · 6 labels",
    "One 6-port charger can feed two modules (6 cups). Velcro ties (5) and the USB tester (7) as on the purchase sheet.",
], size=2.3, lh=1.45)

# steps
s.lines(284, 30, [
    "**SET-UP (5 min)",
    "1  Feet into the plate. Plate on the table or in the case.",
    "2  Charger in its tray beside the module, never covered.",
    "3  Cables up through the centre hole, one to each cup",
    "   top. Labels match: cable 5 → cup 5.",
    "4  Charger → power strip → wall. Red switch ON.",
    "5  Cups in their wells. In low light the loop glows.",
    "6  First time only: USB tester on one cable, about",
    "   4.8 V; after 30 min the charger is warm, not hot.",
    "",
    "**PACK-UP",
    "1  Switch OFF. Unplug the strip from the wall.",
    "2  Unplug the cups. Leave the cables in the centre hole,",
    "   slack tied with velcro under the plate.",
    "",
    "**NEVER charge with the charger shut inside a case.",
], size=2.35, lh=1.42)

# scaling 1:5
k5 = 0.2; cx5, cy5 = 340, 175
s.view_title(284, 132, "LATER: 6 CUPS IN THE CASE", "1:5 · plan · two plates side by side")
s.rect(cx5 - 215 * k5, cy5 - 155 * k5, 430 * k5, 310 * k5, THIN, MUTE, dash="3 1.5")
s.text(cx5 + 215 * k5, cy5 - 155 * k5 - 1.5, "case inside 430 × 310 (TBC)", 2.0, "end", col=MUTE)
for sx_, nums in ((-104, (5, 6, 7)), (104, (8, 9, 10))):
    s.circle(cx5 + sx_ * k5, cy5, D / 2 * k5, LINE, fill="#fff")
    for fc in GLOWCUT.faces():
        s.path(plan_path(fc, cx5 + sx_ * k5, cy5, k5), HAIR, PURPLE, fill=PURPLE_F)
    for (wx, wy), n in zip(WELLS, nums):
        s.circle(cx5 + sx_ * k5 + wx * k5, cy5 - wy * k5, 38 * k5, THIN, fill=FILL)
        s.text(cx5 + sx_ * k5 + wx * k5, cy5 - wy * k5 + 1, str(n), 2.6, "middle", weight=700)
s.hdim(cx5 - 208 * k5, cx5 + 208 * k5, cy5 + 155 * k5, cy5 + 155 * k5 + 6, "416")
s.text(284, cy5 + 155 * k5 + 14, "Station A: cups 5–10 · Station B: 11–15 + 4. Print one module and test first.", 2.2, col=MUTE)
sheets.append(s)

out = HERE / "Circulation_charging_station_3cup_Circuit_CIRC-CS3-01-02_revB_23Nov2026.pdf"
if __name__ == "__main__":
    save(sheets, out, "Charging station 3-cup CIRC-CS3"); print(out)
