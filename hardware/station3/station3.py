"""Circulation 3-cup charging module, v2 "Circuit". Units: mm.

Form: a round disc. One glow loop runs through the three cups like qi round a meridian;
the cables rise from the centre (the source) to each cup. Replaces v1 (triangle, kept in v1_triangle/).
Bed 250 x 250: disc Ø208. Two side by side = 416, inside the case insert area 426 x 306 (TBC).

  well   Ø76 x 2.5 deep (cup lip Ø74, 1 mm clearance, as the cup rest), centres on R54
  loop   one closed glow groove 5 wide x 2.5 deep: on R54 between the cups, then round the outside
         of each cup on the Ø80-90 ring (the cup rest's mark). Fill with the glow mix.
  centre Ø20 cable hole (= finger hole), edges rounded R1.5 so cables are not cut
  feet   3 separate feet Ø22 x 32 (cable space), pegged in on R80 between the wells
Print: plate top up, no supports; feet upright. Build: python station3.py [outdir]
"""
import math
from build123d import *

D = 208; T = 8
WELL_R = 54                         # well centre circle = the loop between cups
WELL_D, WELL_DEPTH = 76, 2.5
LOOP_W, LOOP_DEPTH = 5, 2.5
RING_ID, RING_OD = 80, 90            # around each cup: same ring as the cup rest 'the mark'
NOTCH_W, NOTCH_D = 6, 3
HOLE_D, HOLE_FILLET = 20, 1.5
FOOT_D, FOOT_H, FOOT_R = 22, 32, 80
PEG_D, PEG_H, PEG_CLEAR = 8, 4, 0.4
TOP_FILLET = 2.0
BED = 250
ANG = [90, 210, 330]
FEET_ANG = [270, 30, 150]
P = lambda r, a: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
WELLS = [P(WELL_R, a) for a in ANG]
FEET = [P(FOOT_R, a) for a in FEET_ANG]
S = WELL_R * math.sqrt(3)            # well pitch


LOOP_ROUND = 8                       # radius where the line turns from one cup to the next


def loop_sketch():
    """one closed line: round the outside of each cup on the Ø80-90 ring (the cup rest's mark),
    joined between the cups along R54, with the joins rounded so it reads as one flowing channel."""
    rc = (RING_ID + RING_OD) / 4
    def region(extra):
        with BuildSketch() as u:
            Circle(WELL_R)
            with Locations(*WELLS):
                Circle(rc)
            offset(amount=LOOP_ROUND, kind=Kind.ARC, mode=Mode.REPLACE)
            offset(amount=-LOOP_ROUND + extra, kind=Kind.ARC, mode=Mode.REPLACE)
        return u.sketch
    return region(LOOP_W / 2) - region(-LOOP_W / 2)


def plate() -> Part:
    with BuildPart() as p:
        Cylinder(D / 2, T, align=(Align.CENTER, Align.CENTER, Align.MIN))
        fillet(p.edges().group_by(Axis.Z)[-1], TOP_FILLET)
        chamfer(p.edges().group_by(Axis.Z)[0], 0.6)
        with BuildSketch(Plane.XY.offset(-1)):
            Circle(HOLE_D / 2)
        extrude(amount=T + 2, mode=Mode.SUBTRACT)
        hole_edges = p.edges().filter_by(GeomType.CIRCLE).filter_by(lambda e: abs(e.radius - HOLE_D / 2) < 0.01)
        fillet(hole_edges, HOLE_FILLET)
        with BuildSketch(Plane.XY.offset(T - WELL_DEPTH)):
            with Locations(*WELLS):
                Circle(WELL_D / 2)
        extrude(amount=WELL_DEPTH + 1, mode=Mode.SUBTRACT)
        with BuildSketch(Plane.XY.offset(T - LOOP_DEPTH)):
            add(loop_sketch())
        extrude(amount=LOOP_DEPTH + 1, mode=Mode.SUBTRACT)
        with BuildSketch(Plane.XY.offset(-1)):
            with Locations(*FEET):
                Circle(PEG_D / 2 + PEG_CLEAR / 2)
        extrude(amount=PEG_H + 0.5 + 1, mode=Mode.SUBTRACT)
    return p.part


def glow_fill() -> Part:
    """the cast glow mix in the loop (for renders and volume)."""
    with BuildPart() as p:
        with BuildSketch(Plane.XY.offset(T - LOOP_DEPTH)):
            add(loop_sketch())
        extrude(amount=LOOP_DEPTH - 0.3)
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
    import sys, pathlib, itertools
    out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).parent)
    pl, ft, gl = plate(), foot(), glow_fill()
    for name, part in (("station3_plate", pl), ("station3_foot", ft), ("station3_glow_fill", gl)):
        export_step(part, str(out / f"{name}.step"))
        export_stl(part, str(out / f"{name}.stl"), tolerance=0.002, angular_tolerance=0.03)
    bb = pl.bounding_box()
    print(f"plate {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} vol {pl.volume/1000:.0f} cm3; glow mix {gl.volume/1000:.1f} cm3")
    d = min(math.dist(a, b) for a, b in itertools.combinations(WELLS, 2))
    print(f"pitch {d:.1f}; lip gap {d-74:.1f}; web well-hole {WELL_R - WELL_D/2 - HOLE_D/2:.1f}; rim outside well {D/2 - WELL_R - WELL_D/2:.1f}; "
          f"foot-well {min(math.dist(f, w) for f in FEET for w in WELLS) - FOOT_D/2 - WELL_D/2:.1f}; foot-edge {D/2 - FOOT_R - FOOT_D/2:.1f}; "
          f"wall well-ring {RING_ID/2 - WELL_D/2:.1f}; rim outside ring {D/2 - WELL_R - RING_OD/2:.1f}; loop faces {len(glow_fill().faces())}")
