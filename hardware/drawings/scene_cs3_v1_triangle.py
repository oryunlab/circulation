"""Blender scene: 3-cup charging module. Units mm.
Run: Blender -b --python scene_cs3.py -- <iso|use> <out.png> <anchors.json> <plate.stl> <foot.stl> <cup.stl>"""
import bpy, math, json, sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
MODE, OUT, ANCH, PLATE, FOOT, CUP = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mat(n, c):
    m = bpy.data.materials.new(n); m.diffuse_color = (*c, 1); return m
def imp(p, loc, m):
    bpy.ops.wm.stl_import(filepath=p); o = bpy.context.selected_objects[0]
    o.location = loc; o.data.materials.append(m)
    bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_auto_smooth(angle=math.radians(30)); return o
def box(sx, sy, sz, loc, m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.scale = (sx, sy, sz); o.data.materials.append(m); return o
def cyl(r, h, loc, m, rot=None):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, vertices=48); o = bpy.context.object; o.data.materials.append(m)
    if rot: o.rotation_euler = rot
    return o
def curve(pts, m, rad=2.0):
    cu = bpy.data.curves.new("c", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = rad; cu.bevel_resolution = 3
    sp = cu.splines.new("NURBS"); sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts): p.co = (*c, 1)
    sp.use_endpoint_u = True; sp.order_u = 3
    o = bpy.data.objects.new("c", cu); sc.collection.objects.link(o); o.data.materials.append(m); return o
def text(s, loc, size, m):
    bpy.ops.object.text_add(location=loc); o = bpy.context.object
    o.data.body = s; o.data.size = size; o.data.align_x = "CENTER"; o.data.align_y = "CENTER"; o.data.materials.append(m); return o
PL = mat("plate", (0.17, 0.17, 0.19)); FT = mat("foot", (0.5, 0.5, 0.52)); CU = mat("cup", (0.78, 0.86, 0.97))
CAB = mat("cable", (0.97, 0.97, 0.97)); CHG = mat("chg", (0.12, 0.12, 0.13)); TRAY = mat("tray", (0.88, 0.88, 0.86))
BLK = mat("blk", (0.05, 0.05, 0.05)); STRIP = mat("strip", (0.95, 0.95, 0.94)); RED = mat("red", (0.85, 0.15, 0.12))
TABLE = mat("table", (1, 1, 1)); LAB = mat("lab", (1.0, 0.82, 0.2)); GROM = mat("grom", (0.3, 0.3, 0.3)); WHITE = mat("w", (0.95, 0.95, 0.95))
R = 106 / math.sqrt(3); H, T = 32, 8; ztop = H + T
P = lambda r, a, z=0: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z)
anch = {}
pass  # no table: transparent film, white page behind
lift = 70 if MODE == "iso" else 0
imp(PLATE, (0, 0, H + lift), PL)
for a in (270, 30, 150):
    imp(FOOT, P(64, a), FT)
anch["plate"] = P(R + 46, 210, ztop + lift); anch["foot"] = P(64, 270, 16)
anch["well"] = P(R + 30, 90, ztop + lift); anch["grom"] = P(R / 2, 30, ztop + lift); anch["lift"] = (0, 0, ztop + lift)
anch["notch"] = P(R + 39, 330, ztop + lift); anch["peg"] = P(64, 30, H + 4)
for a in (270, 30, 150):   # rubber grommets
    g = P(R / 2, a); o = bpy.ops.mesh.primitive_torus_add(major_radius=6.5, minor_radius=1.3, location=(g[0], g[1], ztop + lift + 0.4)); bpy.context.object.data.materials.append(GROM)
cups = {}
if MODE == "use":
    for n, a in zip((5, 6, 7), (90, 210, 330)):
        x, y, _ = P(R, a); imp(CUP, (x, y, ztop - 2.5 - 10), CU); cups[n] = (x, y, a)
        anch["n%d" % n] = P(R + 20, a, ztop)
    anch["cup"] = (cups[7][0] + 20, cups[7][1], ztop + 50)
    # charger in its tray, beside the module
    cx0, cy0 = 250, 60
    box(108, 79, 2, (cx0, cy0, 1), TRAY)
    for sx, sy, loc in ((108, 2.5, (cx0, cy0 - 38.25, 9)), (108, 2.5, (cx0, cy0 + 38.25, 9)), (2.5, 79, (cx0 + 52.75, cy0, 9))):
        box(sx, sy, 18, loc, TRAY)
    box(99, 70, 26, (cx0, cy0, 15), CHG)
    ports = []
    for i in range(6):
        py = cy0 - 27 + i * 10.8; box(2, 7, 3, (cx0 - 50, py, 15), BLK); ports.append((cx0 - 51, py, 15))
    anch["charger"] = (cx0 + 20, cy0 - 20, 28); anch["tray"] = (cx0 + 30, cy0 - 39, 8)
    # cables: cup top -> grommet beside it -> under the plate -> charger port
    for k, (n, gang) in enumerate(((5, 30), (6, 150), (7, 270))):
        x, y, a = cups[n]; gx, gy, _ = P(R / 2, gang); top = ztop - 2.5 - 10 + 82
        mx, my = (x + gx) / 2, (y + gy) / 2
        px_, py_, pz_ = ports[k + 1]
        pts = [(x, y, top), (x + (mx - x) * 0.3, y + (my - y) * 0.3, top + 10), (mx, my, top - 5), (gx, gy, ztop + 25), (gx, gy, ztop + 3),
               (gx, gy, H - 8), (gx + 25, gy * 0.6, 10), (110, py_ * 0.7, 6), (px_ - 30, py_, 8), (px_ - 8, py_, pz_), (px_, py_, pz_)]
        curve(pts, CAB, 2.0)
        lb = cyl(3.2, 8, (pts[1][0], pts[1][1], pts[1][2] + 2), LAB); lb.rotation_euler = (0, math.radians(70), math.radians(a))
    anch["cable"] = (120, 15, 8); anch["label"] = (cups[5][0], cups[5][1], ztop - 12.5 + 92)
    # power strip and cords
    px, py = 300, -150
    box(160, 48, 36, (px, py, 18), STRIP); box(18, 26, 6, (px - 62, py, 38), RED)
    for i in range(3): cyl(11, 1, (px - 25 + i * 40, py, 36.6), mat("g", (0.6, 0.6, 0.6)))
    curve([(cx0 + 50, cy0, 12), (cx0 + 80, cy0 - 50, 8), (px - 25, py + 60, 30), (px - 25, py, 40)], BLK, 2.6)
    curve([(px + 80, py, 18), (px + 140, py - 10, 4), (px + 260, py - 120, 4)], BLK, 3.2)
    anch["strip"] = (px - 62, py, 40); anch["wall"] = (px + 250, py - 115, 4)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"; cam.data.clip_end = 20000
if MODE == "use":
    cam.data.ortho_scale = 720; tgt = Vector((130, -30, 40)); cam.location = tgt + Vector((700, -1200, 1100))
else:
    cam.data.ortho_scale = 330; tgt = Vector((0, 0, 50)); cam.location = tgt + Vector((600, -1000, 800))
d = bpy.data.objects.new("t", None); sc.collection.objects.link(d); d.location = tgt
c = cam.constraints.new("TRACK_TO"); c.target = d; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading
sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.cavity_type = "BOTH"; sh.show_object_outline = True
sh.object_outline_color = (0.1, 0.1, 0.1); sh.show_shadows = True; sh.shadow_intensity = .35
sc.render.resolution_x, sc.render.resolution_y = (2000, 1300) if MODE == "use" else (1400, 1100)
sc.view_settings.view_transform = 'Standard'; sc.world = bpy.data.worlds.new("w"); sc.world.color = (1, 1, 1); sc.render.filepath = OUT; sc.render.film_transparent = True
bpy.context.view_layer.update()
out = {k: (lambda p: (p.x, 1 - p.y))(world_to_camera_view(sc, cam, Vector(v))) for k, v in anch.items()}
json.dump(out, open(ANCH, "w")); bpy.ops.render.render(write_still=True)
