"""Circulation 3-cup charging module ("the cupping set", printable). Units: mm.

Why: the printer bed is 250 x 250, so the 426 x 306 one-piece insert cannot be printed.
One module holds 3 cups and fits the bed; two modules side by side make a 6-cup case
(2 x 208 = 416 wide, inside the 426 x 306 insert area, case still TBC).

Layout: wells on an equilateral triangle, so every cup has a free side for the hand.
  well   Ø76 x 2.5 deep  (cup lip Ø74, same 1 mm clearance as the cup rest)
  notch  V 6 x 3 on the outer edge of each well, toward the person
  cable  Ø14 grommet hole between each pair of wells (cable from the cup top, down here)
  lift   Ø26 finger hole in the centre
  feet   3 separate feet Ø22 x 32 (the cable bay), pegged into the plate underside
Print: plate top-up, no supports; feet upright. PETG or PLA, 3 walls, 15 % infill.
Build: python station3.py [outdir]
"""
import math
from build123d import *

S = 106                      # well pitch (side of the triangle): ~32 mm between cup lips
R = S / math.sqrt(3)         # centre -> well centre
EDGE = 51                    # outline = triangle offset by this (well edge -> plate edge 13)
T = 8                        # plate thickness
WELL_D, WELL_DEPTH = 76, 2.5
NOTCH_W, NOTCH_D = 6, 3
GROM_D = 14
LIFT_D = 26
FOOT_D, FOOT_H, FOOT_R = 22, 32, 64      # FOOT_R: centre -> foot, on the edge normals
PEG_D, PEG_H, PEG_CLEAR = 8, 4, 0.4
TOP_FILLET = 2.0
BED = 250

ANG = [90, 210, 330]                                   # well directions (deg); well 1 at the top
WELLS = [(R * math.cos(math.radians(a)), R * math.sin(math.radians(a))) for a in ANG]
MIDS = [(R / 2 * math.cos(math.radians(a)), R / 2 * math.sin(math.radians(a))) for a in (270, 30, 150)]  # edge midpoints
FEET = [(FOOT_R * math.cos(math.radians(a)), FOOT_R * math.sin(math.radians(a))) for a in (270, 30, 150)]


def plate() -> Part:
    with BuildPart() as p:
        with BuildSketch():
            Polygon(*WELLS, align=None)
            offset(amount=EDGE, kind=Kind.ARC)
        extrude(amount=T)
        fillet(p.edges().group_by(Axis.Z)[-1], TOP_FILLET)
        chamfer(p.edges().group_by(Axis.Z)[0], 0.6)
        with BuildSketch(Plane.XY.offset(T - WELL_DEPTH)):
            with Locations(*WELLS):
                Circle(WELL_D / 2)
        extrude(amount=WELL_DEPTH + 1, mode=Mode.SUBTRACT)
        # V-notch on the outer rim of each well, pointing out to the person
        for (x, y), a in zip(WELLS, ANG):
            ux, uy = math.cos(math.radians(a)), math.sin(math.radians(a))
            vx, vy = -uy, ux
            r0 = WELL_D / 2 - 0.5
            pts = [(x + ux * r0 + vx * NOTCH_W / 2, y + uy * r0 + vy * NOTCH_W / 2),
                   (x + ux * r0 - vx * NOTCH_W / 2, y + uy * r0 - vy * NOTCH_W / 2),
                   (x + ux * (r0 + NOTCH_D + 0.5), y + uy * (r0 + NOTCH_D + 0.5))]
            with BuildSketch(Plane.XY.offset(T - WELL_DEPTH)):
                Polygon(*pts, align=None)
            extrude(amount=WELL_DEPTH + 1, mode=Mode.SUBTRACT)
        with BuildSketch(Plane.XY.offset(-1)):
            with Locations(*MIDS):
                Circle(GROM_D / 2)
            Circle(LIFT_D / 2)
        extrude(amount=T + 2, mode=Mode.SUBTRACT)
        with BuildSketch(Plane.XY.offset(-1)):
            with Locations(*FEET):
                Circle(PEG_D / 2 + PEG_CLEAR / 2)
        extrude(amount=PEG_H + 0.5 + 1, mode=Mode.SUBTRACT)
    return p.part


def foot() -> Part:
    with BuildPart() as p:
        Cylinder(FOOT_D / 2, FOOT_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
        chamfer(p.edges().group_by(Axis.Z)[0], 0.8)
        with Locations((0, 0, FOOT_H)):
            Cylinder(PEG_D / 2, PEG_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
        chamfer(p.edges().group_by(Axis.Z)[-1], 0.5)
    return p.part


if __name__ == "__main__":
    import sys, pathlib
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).parent)
    pl, ft = plate(), foot()
    for name, part in (("station3_plate", pl), ("station3_foot", ft)):
        export_step(part, str(out / f"{name}.step"))
        export_stl(part, str(out / f"{name}.stl"), tolerance=0.002, angular_tolerance=0.03)
    bb = pl.bounding_box()
    print(f"plate {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f}  vol {pl.volume/1000:.0f} cm3  fits bed {BED}: {bb.size.X < BED - 10 and bb.size.Y < BED - 10}")
    print(f"foot vol {ft.volume/1000:.1f} cm3")
    # clearances
    import itertools
    d = min(math.dist(a, b) for a, b in itertools.combinations(WELLS, 2))
    print(f"lip-to-lip gap {d - 74:.1f}; web well-grommet {math.dist(WELLS[0], MIDS[1]) - WELL_D/2 - GROM_D/2:.1f}; "
          f"web well-lift {R - WELL_D/2 - LIFT_D/2:.1f}; web grommet-lift {R/2 - GROM_D/2 - LIFT_D/2:.1f}; "
          f"foot-well {min(math.dist(f, w) for f in FEET for w in WELLS) - FOOT_D/2 - WELL_D/2:.1f} (foot under plate, info)")
    print("two side by side:", 2 * bb.size.X, "x", bb.size.Y, "vs insert 426 x 306")
