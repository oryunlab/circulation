"""Technical drawing: cup rest "the mark" + glow test coupon (A3). Geometry comes from ../cup-rest/cup_rest.py."""
import sys, math, base64, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent / "cup-rest"))
from draw import *
from build123d import Face, Plane
import cup_rest as cr

s = Sheet()
s.frame('Cup rest "the mark" + glow test coupon', "Cup rest ×5, coupon ×1", "CIRC-CR-01", "1:1 (detail 4:1)")

# ---------------- PLAN 1:1 ----------------
cx, cy = 118, 122
R = cr.DISC_D / 2
s.view_title(18, 24, "PLAN", "1:1 · top face")
s.text(cx, cy - R - 9, "TOWARD THE LAKE (centre)", 2.4, "middle", col=MUTE, weight=600)
s.text(cx, cy + R + 23, "TOWARD THE PERSON", 2.4, "middle", col=MUTE, weight=600)
# outer edge with notch
nw, nd = cr.NOTCH_W / 2, cr.NOTCH_DEPTH
a0 = math.degrees(math.asin(nw / R))
pts = []
for k in range(0, 361):
    a = 90 + a0 + (360 - 2 * a0) * k / 360
    pts.append((cx + R * math.cos(math.radians(a)), cy - R * math.sin(math.radians(a))))
pts.append((cx + nw, cy - R * math.cos(math.radians(a0)))); pts.append((cx, cy - (R - nd))); pts.append((cx - nw, cy - R * math.cos(math.radians(a0))))
pts = [pts[-1]] + pts[:-1]
s.poly(pts, LINE)
s.circle(cx, cy, R - cr.TOP_FILLET, HAIR, MUTE)             # fillet tangent line
s.circle(cx, cy, cr.RECESS_D / 2, LINE)
s.circle(cx, cy, cr.RING_ID / 2, LINE); s.circle(cx, cy, cr.RING_OD / 2, LINE)
# glow ring tint
s.add(f'<path d="M{cx-cr.RING_OD/2},{cy} a{cr.RING_OD/2},{cr.RING_OD/2} 0 1,0 {cr.RING_OD},0 a{cr.RING_OD/2},{cr.RING_OD/2} 0 1,0 {-cr.RING_OD},0 '
      f'M{cx-cr.RING_ID/2},{cy} a{cr.RING_ID/2},{cr.RING_ID/2} 0 1,1 {cr.RING_ID},0 a{cr.RING_ID/2},{cr.RING_ID/2} 0 1,1 {-cr.RING_ID},0Z" fill="#cfe9c9" fill-rule="evenodd" stroke="none"/>')
s.circle(cx, cy, cr.RING_ID / 2, LINE); s.circle(cx, cy, cr.RING_OD / 2, LINE)
# cable groove + hole
gw, y0, hy = cr.GROOVE_W / 2, cr.RECESS_D / 2 - 1, -cr.HOLE_Y
s.rect(cx - gw, cy + y0, 2 * gw, hy - y0, LINE, fill="#fff")
s.circle(cx, cy + hy, cr.HOLE_D / 2, LINE, fill="#fff")
s.line(cx - gw, cy + hy, cx + gw, cy + hy, HAIR, MUTE)
s.centre(cx, cy, R + 6); s.centre(cx, cy + hy, 7.5)
# cup lip reference
s.circle(cx, cy, cr.CUP_LIP_D / 2, THIN, "#3a6ec2", dash="3 1.5")
# section line A-A
s.line(cx, cy - R - 16, cx, cy - R - 4, 0.6); s.line(cx, cy + R + 4, cx, cy + R + 14, 0.6)
for yy, t in ((cy - R - 16, "A"), (cy + R + 14, "A")):
    s.line(cx, yy, cx + 7, yy, 0.6); s.arrow(cx + 7, yy, 0, 2.4); s.text(cx + 9, yy + 1.2, t, 3.6, weight=700)
# dimensions
def on(r, ang): a = math.radians(ang); return cx + r * math.cos(a), cy - r * math.sin(a)
s.leader(*on(cr.RING_OD / 2, 150), 56, 58, "Ø90 glow ring, outer")
s.leader(*on(cr.RING_ID / 2, 160), 56, 68, "Ø80 glow ring, inner")
s.leader(*on(cr.RECESS_D / 2, 172), 56, 78, "Ø76 cup recess, 2 deep")
s.leader(*on(R, 48), cx + 66, 52, "Ø140 disc, 12 thick")
s.leader(*on(cr.CUP_LIP_D / 2, 68), cx + 44, 63, "Ø74 cup lip (reference only)")
s.leader(cx + nw * 0.6, cy - R + 1.6, cx + 22, 42, "V-notch 8 wide × 4 deep, full height")
s.leader(cx + gw, cy + y0 + 6, cx + 30, cy + y0 + 8, "cable groove 8 wide × 5 deep")
s.leader(*on(cr.HOLE_D / 2, -60) if False else (cx + 3.5, cy + hy + 3.5), cx + 28, cy + hy + 12, "Ø10 hole, through")
s.vdim(cx, cy, cy + hy, cx - 44, "55")

# ---------------- SECTION A-A 1:1 ----------------
part = cr.cup_rest()
sec = part.intersect(Face.make_rect(400, 400, Plane.YZ))
ox, oy = 305, 92          # model y=0 -> sheet x ; model z=0 -> sheet y
s.view_title(232, 24, "SECTION A–A", "1:1 · cut on the centre line, lake to the right")

def face_path(fc, sx, sy, k):
    d = []
    for w in [fc.outer_wire()] + list(fc.inner_wires()):
        ps = []
        for e in w.edges():
            n = 2 if e.geom_type in ("LINE",) or str(e.geom_type).endswith("LINE") else 24
            ps += [e @ (i / n) for i in range(n + 1)]
        # order the points along the wire
        ws = w.edges()
        ps = []
        for e in w.order_edges() if hasattr(w, "order_edges") else ws:
            n = 2 if "LINE" in str(e.geom_type) else 24
            seg = [e @ (i / n) for i in range(n + 1)]
            if ps and (seg[0] - ps[-1]).length > (seg[-1] - ps[-1]).length: seg = seg[::-1]
            ps += seg
        d.append("M" + " L".join(f"{sx + p.Y * k:.3f},{sy - p.Z * k:.3f}" for p in ps) + "Z")
    return " ".join(d)

for i, fc in enumerate(sec.faces()):
    s.hatch(face_path(fc, ox, oy, 1), f"secA{i}", 1.1)
# silhouette beyond the cut on the lake side (disc reaches 70 behind the notch)
s.line(ox + (R - nd), oy - 0.01, ox + R, oy, THIN); s.line(ox + R - cr.TOP_FILLET, oy - cr.DISC_H, ox + (R - nd), oy - cr.DISC_H, THIN)
s.path(f"M{ox+R-cr.TOP_FILLET},{oy-cr.DISC_H} A{cr.TOP_FILLET},{cr.TOP_FILLET} 0 0 1 {ox+R},{oy-cr.DISC_H+cr.TOP_FILLET} L{ox+R},{oy-cr.BOTTOM_CHAMFER}", THIN)
s.line(ox - R - 4, oy, ox + R + 4, oy, HAIR, MUTE, "6 1.5")
s.text(ox + R + 2, oy - 14, "lake →", 2.4, col=MUTE)
s.text(ox - R - 2, oy - 14, "← person", 2.4, "end", col=MUTE)
s.hdim(ox - R, ox + R, oy, oy + 8, "140")
s.vdim(ox + R, oy, oy - cr.DISC_H, ox + R + 8, "12")
s.leader(ox - 55, oy - 6, ox - 66, oy - 20, "Ø10 through")
s.leader(ox - 43, oy - cr.DISC_H + cr.GROOVE_DEPTH, ox - 32, oy - 24, "groove 5 deep")
s.leader(ox + R - 0.9, oy - cr.DISC_H + 0.9, ox + R + 3, oy - 22, "R3 top edge")
s.leader(ox - R + 0.4, oy - 0.3, ox - R + 14, oy + 16, "0.6 × 45° bottom edge")
# detail circle B
bx, by = ox + 41, oy - 10
s.circle(bx, by, 8, THIN, dash="2 1"); s.text(bx + 6, by - 8, "B", 3.4, weight=700)

# ---------------- DETAIL B 4:1 ----------------
k = 4; y_a, y_b, z_a, z_b = 33.5, 49, 5, 19
dx0, dy0 = 238, 212                  # sheet position of model (y_a, z=0)
s.view_title(236, 128, "DETAIL B", "4:1 · recess, land and glow ring (cup lip shown for fit)")
X = lambda y: dx0 + (y - y_a) * k
Z = lambda z: dy0 - z * k
s.add(f'<clipPath id="detB"><rect x="{X(y_a)}" y="{Z(z_b)}" width="{(y_b-y_a)*k}" height="{(z_b-z_a)*k}"/></clipPath><g clip-path="url(#detB)">')
for i, fc in enumerate(sec.faces()):
    s.hatch(face_path(fc, dx0 - y_a * k, dy0, k), f"detB{i}", 2.2)
s.add("</g>")
s.rect(X(y_a), Z(z_b), (y_b - y_a) * k, (z_b - z_a) * k, HAIR, MUTE, dash="2 1")
# cup lip reference (cup STEP): r 29..37, sits on the recess floor, 7 high, R1 corners
s.path(f"M{X(y_a)},{Z(10)} L{X(36)},{Z(10)} A{k},{k} 0 0 0 {X(37)},{Z(11)} L{X(37)},{Z(16)} A{k},{k} 0 0 0 {X(36)},{Z(17)} L{X(y_a)},{Z(17)}",
       THIN, "#3a6ec2", dash="3 1.5")
s.text(X(y_a) + 1.5, Z(17) - 1.5, "cup lip (ref.) r37", 2.3, col="#3a6ec2")
s.hdim_top(X(38), X(40), Z(12), Z(14.2), "2 land")
s.hdim_top(X(40), X(45), Z(12), Z(14.2), "5 ring")
s.leader(X(37.5), Z(11.2), X(41), Z(17.6), "1 clearance each side", size=2.3, dot=True)
s.vdim(X(45), Z(12), Z(9.5), X(47.6), "2.5")
s.text(X(42.5), Z(10.6) + 0.6, "green glow epoxy", 1.8, "middle", col="#2c6b2c")

# ---------------- COUPON 1:1 ----------------
L, W, H = cr.COUPON; gw2 = (cr.RING_OD - cr.RING_ID) / 2
qx, qy = 322, 150
s.view_title(318, 128, "GLOW TEST COUPON", "1:1 · same groove section as the ring")
s.rect(qx, qy, L, W, LINE, rx=3)
for yy in (qy + W / 4, qy + 3 * W / 4):
    gl = cr.COUPON_GROOVE_L
    s.rect(qx + (L - gl) / 2, yy - gw2 / 2, gl, gw2, LINE, rx=gw2 / 2, fill="#cfe9c9")
s.hdim(qx, qx + L, qy + W, qy + W + 7, "60")
s.vdim(qx + L, qy, qy + W, qx + L + 7, "30")
s.hdim_top(qx + (L - cr.COUPON_GROOVE_L) / 2, qx + (L + cr.COUPON_GROOVE_L) / 2, qy, qy - 4, "46")
s.leader(qx + 8, qy + 3 * W / 4 + gw2 / 2, qx - 6, qy + W + 20, "grooves 5 × 2.5 deep · 6 thick", size=2.3)

# ---------------- ISO ----------------
iso = HERE / "cup_rest_iso.png"
if iso.exists():
    s.image(16, 214, 76, 50, "data:image/png;base64," + base64.b64encode(iso.read_bytes()).decode())

# ---------------- NOTES ----------------
s.lines(98, 224, [
    "**NOTES",
    "1  White PLA or PETG, matte stone finish (sand, thin stone-texture spray), same as the centre piece.",
    "   Self-adhesive felt underneath (Ø136 disc).",
    "2  Print flat, top face up, no supports. 3 walls, 4 top layers, 15–20 % infill.",
    "3  Recess Ø76 = cup lip Ø74 (cup file 'cup_updated_2_bop bop v3.step') + 1 mm each side.",
    "   CHANGED from the 12 Nov drawing (Ø74 had no clearance). Check: the cup drops in and sits level.",
    "4  Glow ring groove: flat, clean bottom, leave empty. Bin fills it with green glow powder",
    "   in clear epoxy, slightly proud, then sands flush and polishes (about 24 h cure).",
    "5  The cable groove crosses the glow ring: dam both sides with tape before pouring.",
    "6  Quantity: 5 cup rests (3 + 2 spare) and 1 test coupon. Deliver the coupon first.",
    "7  CAD: hardware/cup-rest/cup_rest_mark.step + .stl, coupon .step + .stl (source cup_rest.py).",
], size=2.45)

out = HERE / "Circulation_cup_rest_drawing_CIRC-CR-01.pdf"
if __name__ == "__main__":
    save([s], out, "Cup rest CIRC-CR-01"); print(out)
