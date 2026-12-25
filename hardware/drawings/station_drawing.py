"""Technical drawings: cup charging station "the cupping set" (2 × A3).
Spec: 3D printing job sheet for MLF, 19 Nov 2026 (priority 3). Items marked TBC need the real case / charger / cards."""
import sys, math, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
from draw import *

# ---------------- parameters (mm) ----------------
CASE_OUT = (450, 330); BASE_H, LID_H = 125, 25           # job sheet
CASE_IN = (430, 310); BASE_IN_D, LID_IN_D = 118, 20      # TBC: measure the real case
INS = (CASE_IN[0] - 4, CASE_IN[1] - 4); INS_T = 8; INS_TOP = 2   # 6 base + 2 top layer
WELL_CUT = 78; WELL_FELT = 76; WELL_D = 2                 # cut Ø78 in the top layer, felt lining -> ~Ø76 (cup lip Ø74)
PITCH_X, ROW_Y = 130, 80
GROM_D, GROM_DX = 14, 54                                  # cable grommet beside each well (USB-C plug passes)
NOTCH_W, NOTCH_D = 6, 3
LIFT = (30, 18); LIFT_X = INS[0] / 2 - 22
BAY = 32                                                  # job sheet says 30; 32 so a 28-high charger + 2 tray floor fits
POST = 20                                                  # support posts 20 × 20 × BAY
CHG = (99, 70, 26)                                         # Anker A2123, size from Flux_station_check_15Nov2026 (TBC with the real part)
TRAY_WALL, TRAY_FLOOR, TRAY_WALL_H = 2.5, 2, 16
CUP_H = 72                                                 # cup STEP: lip bottom to dome top
CARD = (55, 85); POCKET = (CARD[0] + 2, CARD[1] + 2); CARD_GAP = 10; HOLDER_T = 3   # card size TBC
CUPS = {"A": ([5, 6, 7], [8, 9, 10]), "B": ([11, 12, 13], [14, 15, 4])}

sheets = []

# ===================== SHEET 1: insert + section =====================
s = Sheet()
s.frame('Cup charging station "the cupping set"', "Case insert ×2", "CIRC-CS-01", "1:3 (detail 1:1)", sheet="1/3")
k = 1 / 3
# ---- insert plan 1:3 ----
cx, cy = 112, 108
W, H = INS[0] * k, INS[1] * k
s.view_title(18, 24, "INSERT, PLAN", "1:3 · felt side up · Station A numbering (Station B: 11 12 13 / 14 15 4)")
s.rect(cx - W / 2, cy - H / 2, W, H, LINE, rx=2)
s.rect(cx - CASE_IN[0] * k / 2, cy - CASE_IN[1] * k / 2, CASE_IN[0] * k, CASE_IN[1] * k, HAIR, MUTE, dash="3 1.5")
s.text(cx + CASE_IN[0] * k / 2 - 1, cy - CASE_IN[1] * k / 2 - 1.2, "case inside (TBC)", 2.1, "end", col=MUTE)
s.text(cx, cy - H / 2 - 6, "PEOPLE ON THIS SIDE: CUPS 5 6 7", 2.3, "middle", col=MUTE, weight=600)
s.text(cx, cy + H / 2 + 8.5, "PEOPLE ON THIS SIDE: CUPS 8 9 10", 2.3, "middle", col=MUTE, weight=600)
for row, sign in ((0, -1), (1, 1)):
    for i, n in enumerate(CUPS["A"][row]):
        wx, wy = cx + (i - 1) * PITCH_X * k, cy + sign * ROW_Y * k
        s.circle(wx, wy, WELL_CUT / 2 * k, LINE, fill=FILL)
        s.circle(wx, wy, 37 * k, HAIR, "#3a6ec2", dash="2 1")
        ny = wy + sign * WELL_CUT / 2 * k
        s.poly([(wx - NOTCH_W / 2 * k, ny), (wx + NOTCH_W / 2 * k, ny), (wx, ny - sign * NOTCH_D * k)], THIN, fill="#fff")
        s.circle(wx + GROM_DX * k, wy, GROM_D / 2 * k, LINE, fill="#fff")
        s.text(wx, wy - sign * (WELL_CUT / 2 + 9) * k + 1, str(n), 3.2, "middle", weight=700)
        s.centre(wx, wy, 15)
for sx_ in (-1, 1):
    s.rect(cx + sx_ * LIFT_X * k - LIFT[0] * k / 2, cy - LIFT[1] * k / 2, LIFT[0] * k, LIFT[1] * k, LINE, rx=LIFT[1] * k / 2)
# posts (hidden, under)
posts = [(sx_ * (INS[0] / 2 - 25), sy_ * (INS[1] / 2 - 25)) for sx_ in (-1, 1) for sy_ in (-1, 1)] + [(sx_ * 65, sy_ * (INS[1] / 2 - 25)) for sx_ in (-1, 1) for sy_ in (-1, 1)]
for px, py in posts:
    s.rect(cx + px * k - POST * k / 2, cy + py * k - POST * k / 2, POST * k, POST * k, HAIR, MUTE, dash="1.5 1")
# charger tray (hidden, under)
TX, TY = CHG[0] + 2 * TRAY_WALL + 4, CHG[1] + 2 * TRAY_WALL + 4
s.rect(cx - TX * k / 2, cy - TY * k / 2, TX * k, TY * k, HAIR, MUTE, dash="1.5 1")
# dims
s.hdim_top(cx - W / 2, cx + W / 2, cy - H / 2, cy - H / 2 - 12, "426 (case inside − 4, TBC)")
s.vdim(cx + W / 2, cy - H / 2, cy + H / 2, cx + W / 2 + 9, "306 (TBC)")
x0 = cx - PITCH_X * k
s.hdim(x0, cx, cy + H / 2, cy + H / 2 + 14, "130"); s.hdim(cx, cx + PITCH_X * k, cy + H / 2, cy + H / 2 + 14, "130")
s.vdim(cx - W / 2, cy - ROW_Y * k, cy + ROW_Y * k, cx - W / 2 - 9, "160")
wx, wy = cx + PITCH_X * k, cy - ROW_Y * k
s.leader(wx - WELL_CUT / 2 * k * 0.7, wy - WELL_CUT / 2 * k * 0.7, cx + W / 2 + 4, cy - H / 2 - 22, "6 wells Ø78 × 2 deep in the top layer")
s.leader(wx + GROM_DX * k + 1.6, wy - 1.6, cx + W / 2 + 22, cy - H / 2 + 6, "Ø14 cable grommet, 54 from well centre")
s.leader(wx, wy - WELL_CUT / 2 * k + 0.5, cx + W / 2 + 22, cy - H / 2 + 15, "notch 6 × 3, toward the person")
s.leader(cx - LIFT_X * k - LIFT[0] * k / 2 + 0.5, cy + 1.5, cx - W / 2 + 4, cy + H / 2 + 34, "finger slot 30 × 18 (×2); right one = cable exit in use")
s.leader(cx + posts[1][0] * k - POST * k / 2 + 0.5, cy + posts[1][1] * k + POST * k / 2, cx + posts[1][0] * k + 10, cy + H / 2 + 26, "support post 20 × 20 × 32 under (×8, hidden)")
s.leader(cx + TX * k / 2 - 0.5, cy + TY * k / 2 - 0.5, cx + 46, cy + H / 2 + 26, "charger tray under (hidden)")

# ---- section through the closed case 1:3 ----
ox, oy = 238, 168              # model x=0 -> sheet x ; base outside bottom -> sheet y
s.view_title(232, 24, "SECTION THROUGH THE CLOSED CASE", "1:3 · long axis through cups 8 9 10 · case wall thickness TBC")
CW, CH = CASE_OUT[0] * k, (BASE_H + LID_H) * k
x_l = ox + 6
wall = (CASE_OUT[0] - CASE_IN[0]) / 2
bot = (BASE_H - BASE_IN_D)
def X(x): return x_l + (x + CASE_OUT[0] / 2) * k
def Y(z): return oy - z * k
# case shell (outline only)
s.rect(X(-CASE_OUT[0] / 2), Y(BASE_H + LID_H), CW, CH, LINE, rx=3)
s.line(X(-CASE_OUT[0] / 2), Y(BASE_H), X(CASE_OUT[0] / 2), Y(BASE_H), LINE)
s.rect(X(-CASE_IN[0] / 2), Y(BASE_H), CASE_IN[0] * k, BASE_IN_D * k, THIN, MUTE, dash="2 1")
s.rect(X(-CASE_IN[0] / 2), Y(BASE_H + LID_IN_D), CASE_IN[0] * k, LID_IN_D * k, THIN, MUTE, dash="2 1")
fl = bot
# posts
for px in (-(INS[0] / 2 - 25), -65, 65, INS[0] / 2 - 25):
    s.rect(X(px - POST / 2), Y(fl + BAY), POST * k, BAY * k, THIN, fill="#ddd")
# insert
s.rect(X(-INS[0] / 2), Y(fl + BAY + INS_T), INS[0] * k, INS_T * k, LINE, fill=FILL)
s.line(X(-INS[0] / 2), Y(fl + BAY + INS_T - INS_TOP), X(INS[0] / 2), Y(fl + BAY + INS_T - INS_TOP), HAIR, MUTE)
# charger tray + charger
tx0 = -TX / 2
s.rect(X(tx0), Y(fl + TRAY_FLOOR + TRAY_WALL_H), TX * k, (TRAY_FLOOR + TRAY_WALL_H) * k, THIN, fill="#fff")
s.rect(X(-CHG[0] / 2), Y(fl + TRAY_FLOOR + CHG[2]), CHG[0] * k, CHG[2] * k, THIN, "#3a5a80", fill="#cfd8e3")
s.text(X(0), Y(fl + TRAY_FLOOR + CHG[2] / 2) + 0.8, "charger", 1.9, "middle", col="#1f3550")
# cups
top_ins = fl + BAY + INS_T
for i in (-1, 0, 1):
    xc = i * PITCH_X; z0 = top_ins - WELL_D
    r = 35
    s.path(f"M{X(xc-37)},{Y(z0)} L{X(xc-37)},{Y(z0+7)} L{X(xc-r)},{Y(z0+7)} L{X(xc-r)},{Y(z0+CUP_H-r)} "
           f"A{r*k},{r*k} 0 0 1 {X(xc+r)},{Y(z0+CUP_H-r)} L{X(xc+r)},{Y(z0+7)} L{X(xc+37)},{Y(z0+7)} L{X(xc+37)},{Y(z0)} Z", THIN, fill="#eef3fb")
    # cable from cup top, down the back to the grommet
    s.path(f"M{X(xc)},{Y(z0+CUP_H)} C{X(xc+18)},{Y(z0+CUP_H+10)} {X(xc+GROM_DX)},{Y(z0+CUP_H-10)} {X(xc+GROM_DX)},{Y(top_ins)} "
           f"L{X(xc+GROM_DX)},{Y(fl+6)} Q{X(xc+GROM_DX)},{Y(fl+3)} {X(0)},{Y(fl+4)}", HAIR, "#3a6ec2", dash="2 1")
cup_top = top_ins - WELL_D + CUP_H
# dims
s.vdim(X(CASE_OUT[0] / 2), Y(0), Y(BASE_H), X(CASE_OUT[0] / 2) + 8, "125")
s.vdim(X(CASE_OUT[0] / 2), Y(BASE_H), Y(BASE_H + LID_H), X(CASE_OUT[0] / 2) + 8, "25")
s.vdim(X(-CASE_OUT[0] / 2), Y(fl), Y(fl + BAY), X(-CASE_OUT[0] / 2) - 6, "32 bay")
s.hdim(X(-CASE_OUT[0] / 2), X(CASE_OUT[0] / 2), Y(0), Y(0) + 8, "450 outside")
s.leader(X(PITCH_X), Y(cup_top), X(PITCH_X) - 10, Y(BASE_H + LID_H) - 8, f"cup top {cup_top:.0f} above case bottom: about {BASE_H+LID_H-5-cup_top:.0f} left for the cable plug (lid wall 5, TBC)")
s.leader(X(-INS[0] / 2) + 3, Y(fl + BAY + INS_T) + 0.5, X(-CASE_OUT[0] / 2) + 8, Y(0) + 17, "insert 8 thick: 6 ply + 2 top layer, felt")
s.leader(X(CHG[0] / 2) - 2, Y(fl + 10), X(CHG[0] / 2) + 16, Y(0) + 23, "charger in vented tray (lifts out)")

# ---- detail C 1:1: well edge build-up ----
dx, dy = 250, 236
s.view_title(232, 200, "DETAIL C", "1:1 · well edge build-up")
s.rect(dx, dy - 6, 60, 6, THIN, fill="#efe9dd"); s.text(dx + 62, dy - 2.2, "6 ply base (or print)", 2.2)
s.rect(dx, dy - 8, 21, 2, THIN, fill="#d8cdb6"); s.rect(dx + 21 + 0, dy - 8, 0.01, 2, HAIR)
s.rect(dx + 39 + 0, dy - 8, 21, 2, THIN, fill="#d8cdb6")
s.path(f"M{dx},{dy-9} L{dx+20},{dy-9} L{dx+20},{dy-6.0} L{dx+40},{dy-6.0} L{dx+40},{dy-9} L{dx+60},{dy-9}", 0.9, "#333")
s.text(dx + 62, dy - 8.2, "2 top layer, Ø78 holes", 2.2); s.text(dx + 62, dy - 11.6, "1 dark felt, wraps into the well", 2.2)
s.hdim_top(dx + 21, dx + 39, dy - 9, dy - 15, "Ø76 after felt (cut Ø78)")
s.text(dx, dy + 5, "Laminating a 2 mm top layer with Ø78 holes onto 6 mm ply gives clean 2 mm wells without milling.", 2.2, col=MUTE)
s.text(dx, dy + 8.5, "Cup lip is Ø74 (cup file): Ø76 after felt leaves 1 mm each side.", 2.2, col=MUTE)
sheets.append(s)

# ===================== SHEET 2: tray, posts, lid card holder =====================
s = Sheet()
s.frame('Cup charging station "the cupping set"', "Charger tray, posts, lid card holder", "CIRC-CS-02", "1:2 / 1:3", sheet="2/3")
# ---- charger tray 1:2 ----
k2 = 1 / 2
tx, ty = 30, 48
s.view_title(18, 24, "CHARGER TRAY", "1:2 · plan and side · print, PETG · fits Anker A2123 (99 × 70 × 26, TBC)")
TW, TL = TX * k2, TY * k2
s.rect(tx, ty, TW, TL, LINE, rx=2)
s.rect(tx + TRAY_WALL * k2, ty + TRAY_WALL * k2, (TX - 2 * TRAY_WALL) * k2, (TY - 2 * TRAY_WALL) * k2, THIN)
for i in range(7):
    sx_ = tx + ((TX - 76) / 2 + i * 12) * k2
    s.rect(sx_, ty + 14 * k2, 4 * k2, (TY - 28) * k2, THIN, rx=1, fill="#fff")
s.rect(tx + TW - 0.01, ty + (TY / 2 - 30) * k2, 0.01, 60 * k2, 1.2, "#fff")
s.line(tx + TW, ty + (TY / 2 - 30) * k2, tx + TW, ty + (TY / 2 + 30) * k2, 0.9, "#fff")
s.hdim_top(tx, tx + TW, ty, ty - 6, f"{TX:.0f}")
s.vdim(tx, ty, ty + TL, tx - 6, f"{TY:.0f}")
s.leader(tx + ((TX - 76) / 2 + 3 * 12 + 2) * k2, ty + TL / 2, tx + TW + 10, ty + TL + 10, f"7 vent slots 4 × {TY - 28:.0f} in the floor", size=2.3)
s.leader(tx + TW, ty + TL / 2 - 8, tx + TW + 10, ty - 2, "port end open 60 wide (USB-A ports)", size=2.3)
# side
sy0 = ty + TL + 30
s.rect(tx, sy0 - (TRAY_FLOOR + TRAY_WALL_H) * k2, TW, (TRAY_FLOOR + TRAY_WALL_H) * k2, LINE)
s.rect(tx + (TX - CHG[0]) / 2 * k2, sy0 - (TRAY_FLOOR + CHG[2]) * k2, CHG[0] * k2, CHG[2] * k2, THIN, "#3a5a80", fill="#cfd8e3", dash="2 1")
s.vdim(tx + TW, sy0, sy0 - (TRAY_FLOOR + TRAY_WALL_H) * k2, tx + TW + 6, f"{TRAY_FLOOR + TRAY_WALL_H:.0f} walls")
s.vdim(tx + TW, sy0, sy0 - (TRAY_FLOOR + CHG[2]) * k2, tx + TW + 22, f"{TRAY_FLOOR + CHG[2]:.0f} with charger, fits the 32 bay")
s.text(tx, sy0 + 6, "Side view. Walls 2.5, floor 2, 2 mm play around the charger. Low walls so the charger top stays open to air.", 2.2, col=MUTE)
s.text(tx, sy0 + 9.6, "Lift it out by the charger body; the six USB-A cables stay plugged in.", 2.2, col=MUTE)

# ---- support post 1:1 ----
px0, py0 = 180, 60
s.view_title(176, 24, "SUPPORT POST ×8", "1:1 · print or hardwood")
s.rect(px0, py0, POST, BAY, LINE, fill=FILL)
s.circle(px0 + POST / 2, py0 + 4, 1.6, THIN)
s.hdim_top(px0, px0 + POST, py0, py0 - 5, "20")
s.vdim(px0 + POST, py0, py0 + BAY, px0 + POST + 6, "32")
s.text(px0, py0 + BAY + 7, "Glued and screwed to the underside of the insert,", 2.2, col=MUTE)
s.text(px0, py0 + BAY + 10.5, "so the insert lifts out as one piece. Positions on CIRC-CS-01.", 2.2, col=MUTE)

# ---- lid card holder 1:3 ----
k3 = 1 / 3
lx, ly = 118, 192
LW, LH = INS[0] * k3, INS[1] * k3
s.view_title(18, 138, "LID CARD HOLDER", "1:3 · 3 mm plate, felt-covered, glued into the lid · cards 55 × 85 (TBC: match the printed QR cards)")
s.rect(lx - LW / 2, ly - LH / 2 + 15, LW, LH, LINE, rx=2)
tot = 6 * POCKET[0] + 5 * CARD_GAP
for i in range(6):
    qx = lx - tot / 2 * k3 + i * (POCKET[0] + CARD_GAP) * k3
    qy = ly + 15 - POCKET[1] / 2 * k3
    s.rect(qx, qy, POCKET[0] * k3, POCKET[1] * k3, LINE, fill="#fff")
    s.path(f"M{qx + POCKET[0]*k3/2 - 10*k3},{qy + POCKET[1]*k3} A{10*k3},{10*k3} 0 0 0 {qx + POCKET[0]*k3/2 + 10*k3},{qy + POCKET[1]*k3}", THIN)
    s.rect(qx - 1, qy + POCKET[1] * k3 * 0.62, POCKET[0] * k3 + 2, 10 * k3, HAIR, "#7a4", fill="#e6f0d8")
    s.text(qx + POCKET[0] * k3 / 2, qy - 2, str(CUPS["A"][i // 3][i % 3]), 2.8, "middle", weight=700)
s.hdim(lx - tot / 2 * k3, lx - tot / 2 * k3 + POCKET[0] * k3, ly + 15 + LH / 2, ly + 15 + LH / 2 + 7, "57")
s.hdim(lx - tot / 2 * k3 + POCKET[0] * k3, lx - tot / 2 * k3 + (POCKET[0] + CARD_GAP) * k3, ly + 15 + LH / 2, ly + 15 + LH / 2 + 7, "10")
s.vdim(lx + tot / 2 * k3, ly + 15 - POCKET[1] / 2 * k3, ly + 15 + POCKET[1] / 2 * k3, lx + LW / 2 + 6, "87")
s.hdim_top(lx - LW / 2, lx + LW / 2, ly - LH / 2 + 15, ly - LH / 2 + 8, "426 × 306 (TBC, = insert)")
s.leader(lx + tot / 2 * k3 - 2, ly + 15 + POCKET[1] * k3 * 0.12 + 7, lx + LW / 2 + 14, ly - 6, "6 pockets 57 × 87, through the 3 mm plate", size=2.3)
s.leader(lx + tot / 2 * k3 - 4, ly + 15 + POCKET[1] / 2 * k3, lx + LW / 2 + 14, ly + 30, "thumb cut R10 below each pocket", size=2.3)
s.leader(lx + tot / 2 * k3 + 0.5, ly + 15 + POCKET[1] * k3 * 0.62 - POCKET[1] * k3 / 2 + 1.5, lx + LW / 2 + 14, ly + 18, "10 mm elastic band across each pocket", size=2.3)

# ---- notes ----
s.lines(250, 52, [
    "**NOTES",
    "1  The case is the station: open it on the kit table, six cups ready, each",
    "   on its own cable. Station A: cups 5–10. Station B: 11–15 + spare 4.",
    "2  TBC before cutting: case inside size (drawn 430 × 310 × 118 base,",
    "   20 lid), the real charger size, and the QR card size.",
    "3  Insert: 6 mm ply + 2 mm top layer (ply, acrylic or print), dark felt",
    "   over the top, wrapped into the wells. Wells Ø78 cut → Ø76 with felt.",
    "4  Bay 32 (job sheet said 30): a 26-28 high charger on a 2 mm tray floor",
    "   needs 28-30; the rest is room for cables and air.",
    "5  Charger: 6-port, 5 V / 12 A shared (~60 W), ≥1.5 A per port, USB-A.",
    "   Cables 1 m USB-A → USB-C, data-capable, 3 A. Slack lives in the bay.",
    "6  Heat: the charger must not run closed in the bay. In use it sits",
    "   beside the case in its tray, cables through the open lid.",
    "7  Mains cable leaves through a rounded side grommet with strain",
    "   relief; rounded grommets wherever a cable leaves the case.",
    "8  Check: each cup in its well with cable connected and the lid closes;",
    "   tray lifts out with cables attached; six cups charge 30 min,",
    "   charger stays cool.",
"9  How the parts work together, set-up and pack-up: CIRC-CS-03.",
], size=2.35)
sheets.append(s)

# ===================== SHEET 3: how it works =====================
import base64, json
s = Sheet()
s.frame('Cup charging station "the cupping set"', "How the parts work together", "CIRC-CS-03", "not to scale", sheet="3/3")
def img(path, x, y, w, h):
    s.image(x, y, w, h, "data:image/png;base64," + base64.b64encode((HERE / path).read_bytes()).decode())
def halo(x, y, txt, size=2.5, anchor="start", weight=600):
    s.add(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" stroke="#fff" stroke-width="1.1" paint-order="stroke" fill="#111">{html.escape(txt)}</text>')
def call(ax, ay, lx, ly, tag, txt, filled=True, side=1):
    s.line(ax, ay, lx, ly, 0.3, "#111"); s.circle(ax, ay, 0.7, 0.1, fill="#111")
    s.circle(lx, ly, 3.0, 0.35, fill="#111" if filled else "#fff")
    s.text(lx, ly + 1.05, tag, 2.9, "middle", weight=700, col="#fff" if filled else "#111")
    halo(lx + side * 4.4, ly + 0.95, txt, 2.45, "start" if side > 0 else "end")
import html
U = json.load(open(HERE / "station_use.json")); O = json.load(open(HERE / "station_open.json"))
ux, uy, uw, uh = 14, 31, 252, 252 * 1300 / 2000
ox_, oy_, ow, oh = 272, 31, 134, 134 * 1300 / 2000
P = lambda a, X, Y, Wd, Ht: (X + a[0] * Wd, Y + a[1] * Ht)
s.view_title(18, 24, "IN USE", "lid open · six cups on charge · charger beside the case in its tray · one switch on the power strip")
img("station_use.png", ux, uy, uw, uh)
u = lambda k: P(U[k], ux, uy, uw, uh)
call(*u("case"), 22, 118, "A", "hard case (RMIT, Asaki AK-9966)", False)
call(*u("insert"), 30, 74, "B", "felt insert with 6 numbered wells", False)
lx, ly = u("lid"); call(lx, max(ly, uy + 8), 120, 38, "E", "lid: 6 QR guide cards", False, -1)
call(*u("label"), 70, 50, "6", "number label on each cable (cup 5 = cable 5)", True, -1)
call(*u("grommet"), 150, 56, "4", "rubber grommet: cable goes down here", True)
call(*u("cable"), 214, 76, "2", "6 USB-A → USB-C cables, 1 m", True)
call(*u("slot"), 214, 98, "F", "right finger slot = cable exit", False)
call(*u("charger"), 252, 120, "1", "6-port charger, outside the case", True, -1)
call(*u("tray"), 252, 140, "D", "vented charger tray", False, -1)
call(*u("strip"), 120, 168, "3", "power strip: red switch = whole station on/off", True, -1)
wx, wy = u("wall"); halo(wx - 2, min(wy, uy + uh - 2), "to the wall socket", 2.4, "end", 400)

s.view_title(270, 24, "SET-UP / PACK-UP: LIFT THE INSERT", "cups off · insert lifted on its posts · charger tray lives in the bay for travel")
img("station_open.png", ox_, oy_, ow, oh)
o = lambda k: P(O[k], ox_, oy_, ow, oh)
call(*o("insert"), 280, 48, "B", "insert + posts lift out as one", False)
call(*o("post"), 336, 111, "C", "posts", False)
call(*o("charger"), 290, 111, "1", "charger in tray", True)
call(*o("velcro"), 368, 111, "5", "velcro ties", True)
call(*o("grommet"), 398, 58, "4", "", True)
call(*o("slot"), 398, 72, "F", "", False)

# power flow
fy = 206
s.text(18, fy - 9, "WHERE THE POWER GOES", 3.2, weight=700)
boxes = [("wall socket", None), ("power strip", "3"), ("charger", "1"), ("6 cables", "2"), ("grommets", "4"), ("6 cups", None)]
bx = 18; bw_, bh_ = 33, 11
subs = ["230 V", "switch + breaker", "5 V, 6 ports", "numbered 4–15", "through the insert", "into the top"]
for i, ((name, tag), sub) in enumerate(zip(boxes, subs)):
    x = bx + i * (bw_ + 9)
    s.rect(x, fy, bw_, bh_, 0.4, fill="#f4f2ee", rx=1.5)
    s.text(x + bw_ / 2, fy + 4.6, name, 2.6, "middle", weight=700)
    s.text(x + bw_ / 2, fy + 8.6, sub, 2.0, "middle", col=MUTE)
    if tag:
        s.circle(x + 2.5, fy, 2.4, 0.3, fill="#111"); s.text(x + 2.5, fy + 0.9, tag, 2.4, "middle", weight=700, col="#fff")
    if i < len(boxes) - 1:
        s.line(x + bw_ + 1, fy + bh_ / 2, x + bw_ + 7.5, fy + bh_ / 2, 0.5); s.arrow(x + bw_ + 8, fy + bh_ / 2, 0, 2)

# key
ky = 232
s.text(18, ky, "KEY", 3.2, weight=700)
key1 = ["1  6-port USB charger (Anker A2123 or same spec)", "2  USB-A → USB-C cable 1 m, data, 3 A (×14)", "3  power strip with switch + breaker",
        "4  rubber grommets, 14 mm hole", "5  velcro cable ties", "6  cable number labels", "7  USB power tester (set-up check only)"]
key2 = ["A  hard case, Asaki AK-9966 (RMIT, ordered 18 Nov)", "B  felt insert with 6 wells (MLF, CIRC-CS-01)", "C  support posts ×8 (MLF, CIRC-CS-02)",
        "D  vented charger tray (MLF, CIRC-CS-02)", "E  lid card holder + QR cards (MLF)", "F  cable exit = right finger slot (MLF)"]
s.text(18, ky + 5, "Bought by MLF (purchase sheet, 23 Nov):", 2.3, col=MUTE)
s.lines(18, ky + 9.5, key1, size=2.4, lh=1.35)
s.text(128, ky + 5, "Made or supplied:", 2.3, col=MUTE)
s.lines(128, ky + 9.5, key2, size=2.4, lh=1.35)

# steps
sx0, sy0 = 272, 152
s.lines(sx0, sy0, [
    "**SET-UP (once per event, 5 min)",
    "1  Open the lid. Lift the insert out by the two finger slots.",
    "2  Take the charger tray out of the bay. Put the insert back.",
    "3  Feed the cable bundle up through the right slot (F) and set",
    "   the tray on the table beside the case, not inside it.",
    "4  Charger → power strip → wall. Red switch ON.",
    "5  Put each cup in its numbered well, cable through its grommet.",
    "6  First time only: USB tester (7) on one cable, about 4.8 V;",
    "   after 30 min the charger is warm, not hot.",
    "",
    "**PACK-UP",
    "1  Switch OFF. Unplug the strip from the wall.",
    "2  Cups out. Lift the insert. Tray into the bay, slack held with",
    "   velcro ties (5). Insert back on its posts.",
    "3  Cups back in their wells. Close the lid: no cable pinched.",
    "",
    "**NEVER: charge with the charger shut inside the case.",
], size=2.4, lh=1.42)
sheets.append(s)

out = HERE / "Circulation_charging_station_drawings_CIRC-CS-01-03.pdf"
if __name__ == "__main__":
    save(sheets, out, "Charging station CIRC-CS"); print(out)
