"""Circulation cup rest "the mark" + glow test coupon. Units: mm.

Sources:
  05 Design/Circulation_mark_rest_cupping_set_v2_12Nov2026.png
  3D printing job sheet for MLF, 19 Nov 2026 (priority 2)
  Cup file: 3D Print File/cup/cup_updated_2_bop bop v3.step
    -> cup lip is Ø74 at its widest (Ø72 touching the table), 7 high.
    -> so the recess is Ø76 (1 mm clearance per side), not the Ø74 drawn on 12 Nov.

All cups run on USB-C cables (job sheet 19 Nov), so there is one version, with the cable path.
Build:  python cup_rest.py [outdir]
"""
from build123d import *

# ---- parameters ----
DISC_D, DISC_H = 140, 12
TOP_FILLET, BOTTOM_CHAMFER = 3.0, 0.6
CUP_LIP_D = 74                           # from the cup STEP
RECESS_D, RECESS_DEPTH = CUP_LIP_D + 2, 2.0
RING_ID, RING_OD, RING_DEPTH = 80, 90, 2.5
NOTCH_W, NOTCH_DEPTH = 8, 4              # V-notch in the outer edge, toward the lake (+Y)
GROOVE_W, GROOVE_DEPTH = 8, 5            # cable groove, toward the person (-Y)
HOLE_D, HOLE_Y = 10, -55                 # cable drops through here, under the cloth
COUPON = (60, 30, 6)                     # glow-mix test coupon: two straight grooves, same section as the ring
COUPON_GROOVE_L = 46


def cup_rest() -> Part:
    top = DISC_H
    with BuildPart() as p:
        Cylinder(DISC_D / 2, DISC_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
        fillet(p.edges().group_by(Axis.Z)[-1], TOP_FILLET)
        chamfer(p.edges().group_by(Axis.Z)[0], BOTTOM_CHAMFER)
        with BuildSketch(Plane.XY.offset(top - RECESS_DEPTH)):
            Circle(RECESS_D / 2)
        extrude(amount=RECESS_DEPTH + 1, mode=Mode.SUBTRACT)
        with BuildSketch(Plane.XY.offset(top - RING_DEPTH)):
            Circle(RING_OD / 2)
            Circle(RING_ID / 2, mode=Mode.SUBTRACT)
        extrude(amount=RING_DEPTH + 1, mode=Mode.SUBTRACT)
        r = DISC_D / 2
        with BuildSketch(Plane.XY.offset(-1)):
            Polygon((-NOTCH_W / 2, r + 1), (NOTCH_W / 2, r + 1), (0, r - NOTCH_DEPTH), align=None)
        extrude(amount=DISC_H + 2, mode=Mode.SUBTRACT)
        y0 = -(RECESS_D / 2 - 1)
        with BuildSketch(Plane.XY.offset(top - GROOVE_DEPTH)):
            with Locations((0, (y0 + HOLE_Y) / 2)):
                Rectangle(GROOVE_W, abs(HOLE_Y - y0))
        extrude(amount=GROOVE_DEPTH + 1, mode=Mode.SUBTRACT)
        with BuildSketch(Plane.XY.offset(-1)):
            with Locations((0, HOLE_Y)):
                Circle(HOLE_D / 2)
        extrude(amount=DISC_H + 2, mode=Mode.SUBTRACT)
    return p.part


def coupon() -> Part:
    w = (RING_OD - RING_ID) / 2
    L, W, H = COUPON
    with BuildPart() as p:
        Box(L, W, H, align=(Align.CENTER, Align.CENTER, Align.MIN))
        fillet(p.edges().filter_by(Axis.Z), 3)
        with BuildSketch(Plane.XY.offset(H - RING_DEPTH)):
            with Locations((0, -W / 4), (0, W / 4)):
                SlotCenterToCenter(COUPON_GROOVE_L - w, w)
        extrude(amount=RING_DEPTH + 1, mode=Mode.SUBTRACT)
    return p.part


if __name__ == "__main__":
    import sys, pathlib
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).parent)
    for name, part in (("cup_rest_mark", cup_rest()), ("cup_rest_glow_test_coupon", coupon())):
        export_step(part, str(out / f"{name}.step"))
        export_stl(part, str(out / f"{name}.stl"), tolerance=0.002, angular_tolerance=0.03)
        bb = part.bounding_box()
        print(f"{name}: {bb.size.X:.1f} × {bb.size.Y:.1f} × {bb.size.Z:.1f} mm, volume {part.volume/1000:.1f} cm³, valid={part.is_valid()}")
