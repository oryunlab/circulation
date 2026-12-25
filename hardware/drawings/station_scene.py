"""Blender scene: charging station 'the cupping set' with the purchased parts. Units = mm.
Run: Blender -b --python station_scene.py -- <mode: use|open> <out.png> <anchors.json>"""
import bpy, math, json, sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
argv = sys.argv[sys.argv.index("--") + 1:]
MODE, OUT, ANCH = argv[0], argv[1], argv[2]
CUP_STL = argv[3]

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
COL = {}
def mat(name, rgb):
    if name in COL: return COL[name]
    m = bpy.data.materials.new(name); m.diffuse_color = (*rgb, 1); COL[name] = m; return m
def box(name, sx, sy, sz, loc, m, rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object
    o.scale = (sx, sy, sz); o.name = name; o.data.materials.append(m)
    if rot: o.rotation_euler = rot
    return o
def cyl(name, r, h, loc, m, verts=64):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, vertices=verts); o = bpy.context.object
    o.name = name; o.data.materials.append(m); return o
def torus(name, R, r, loc, m):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc); o = bpy.context.object
    o.name = name; o.data.materials.append(m); return o
def curve(name, pts, m, rad=2.2):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = rad; cu.bevel_resolution = 3
    sp = cu.splines.new("NURBS"); sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts): p.co = (*c, 1)
    sp.use_endpoint_u = True; sp.order_u = 3
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); o.data.materials.append(m); return o
def text(s, loc, size, m, rot=(0, 0, 0)):
    bpy.ops.object.text_add(location=loc, rotation=rot); o = bpy.context.object
    o.data.body = s; o.data.size = size; o.data.align_x = "CENTER"; o.data.align_y = "CENTER"; o.data.materials.append(m); return o

CASE = mat("case", (0.68, 0.7, 0.73)); CASE_IN = mat("caseinner", (0.18, 0.18, 0.2))
FELT = mat("felt", (0.16, 0.16, 0.17)); WELL = mat("well", (0.09, 0.09, 0.1))
CUPM = mat("cup", (0.78, 0.86, 0.97)); BLK = mat("black", (0.05, 0.05, 0.05))
CHG = mat("charger", (0.12, 0.12, 0.13)); TRAY = mat("tray", (0.88, 0.88, 0.86))
STRIP = mat("strip", (0.95, 0.95, 0.94)); RED = mat("red", (0.85, 0.15, 0.12))
CAB = mat("cable", (0.97, 0.97, 0.97)); WHITE = mat("white", (0.95, 0.95, 0.95))
POST = mat("post", (0.78, 0.68, 0.5)); TABLE = mat("table", (1.0, 1.0, 1.0)); VEL = mat("velcro", (0.2, 0.35, 0.75))
LAB = mat("label", (1.0, 0.82, 0.2))

L, W, H, T, FL = 450, 330, 125, 10, 7          # case outside, wall, floor
BAY, INS_T = 32, 8
z_ins = FL + BAY; z_top = z_ins + INS_T
anch = {}

# table
box("table", 1600, 1200, 4, (150, 0, -2), TABLE)
# base shell
box("floor", L, W, FL, (0, 0, FL / 2), CASE)
for nm, sx, sy, loc in (("wF", L, T, (0, -W / 2 + T / 2, H / 2)), ("wB", L, T, (0, W / 2 - T / 2, H / 2)),
                        ("wL", T, W, (-L / 2 + T / 2, 0, H / 2)), ("wR", T, W, (L / 2 - T / 2, 0, H / 2))):
    box(nm, sx, sy, H, loc, CASE)
box("floorin", L - 2 * T, W - 2 * T, 0.5, (0, 0, FL + 0.25), CASE_IN)
# lid (hinged at the back top edge, open ~105°)
import bmesh
lid_parts = [box("lidtop", L, W, 5, (0, 0, 22.5), CASE)] + [
    box("lw" + str(i), *dims, CASE) for i, dims in enumerate(((L, T, 20, (0, -W / 2 + T / 2, 10)), (L, T, 20, (0, W / 2 - T / 2, 10)),
                                                              (T, W, 20, (-L / 2 + T / 2, 0, 10)), (T, W, 20, (L / 2 - T / 2, 0, 10))))]
lid_parts.append(box("lidfelt", L - 2 * T, W - 2 * T, 1, (0, 0, 19.5), FELT))
for i in range(6):   # card pockets with cards
    box("card" + str(i), 55, 85, 0.8, (-(6 * 57 + 50) / 2 + 28.5 + i * 67, 0, 18.6), WHITE)
pivot = bpy.data.objects.new("lidpivot", None); sc.collection.objects.link(pivot)
pivot.location = (0, W / 2, H)
for o in lid_parts + [x for x in bpy.data.objects if x.name.startswith("card")]:
    o.location = Vector(o.location) + Vector((0, -W / 2, 0))   # relative to hinge
    o.parent = pivot
pivot.rotation_euler = (math.radians(-105 if MODE == "use" else -115), 0, 0)
anch["lid"] = (0, W / 2 + 40, H + 230)

# posts and insert
lift = 0 if MODE == "use" else 230
posts = [(sx * (213 - 25), sy * (153 - 25)) for sx in (-1, 1) for sy in (-1, 1)] + [(sx * 65, sy * (153 - 25)) for sx in (-1, 1) for sy in (-1, 1)]
for i, (px, py) in enumerate(posts):
    box("post" + str(i), 20, 20, BAY, (px, py, FL + BAY / 2 + lift), POST)
box("insert", 426, 306, INS_T - 1, (0, 0, z_ins + 3.5 + lift), POST)
box("insfelt", 426, 306, 1, (0, 0, z_top - 0.5 + lift), FELT)
anch["insert"] = (-65, 0, z_top + lift) if MODE == "use" else (-150, -120, z_top + lift)
anch["post"] = (posts[2][0], posts[2][1] - 10, FL + 10 + lift) if MODE == "open" else None
cups = {}
nums = {(0, 0): 5, (0, 1): 6, (0, 2): 7, (1, 0): 8, (1, 1): 9, (1, 2): 10}
for (row, col), n in nums.items():
    x, y = (col - 1) * 130, (80 if row == 0 else -80)
    cyl("well%d" % n, 39, 1, (x, y, z_top + 0.6 + lift), WELL)
    torus("grom%d" % n, 7.5, 2.2, (x + 54, y, z_top + 1 + lift), BLK)
    text(str(n), (x, y + (56 if row == 0 else -56), z_top + 1.2 + lift), 20, WHITE)
    cups[n] = (x, y)
for sx_ in (-1, 1):   # finger slot / cable exit
    box("slot%d" % sx_, 30, 18, 1.2, (sx_ * 191, 0, z_top + 0.6 + lift), BLK)
anch["grommet"] = (54, 80, z_top + lift) if MODE == "use" else (130 + 54, 80, z_top + lift)
anch["slot"] = (196, 0, z_top + 18) if MODE == "use" else (191, 0, z_top + lift)

# cups (use mode only)
if MODE == "use":
    for n, (x, y) in cups.items():
        bpy.ops.wm.stl_import(filepath=CUP_STL); o = bpy.context.selected_objects[0]
        o.name = "cup%d" % n; o.location = (x, y, z_top - 2 - 10); o.data.materials.append(CUPM)
        bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_auto_smooth(angle=math.radians(30))
    anch["cup"] = (cups[7][0] - 20, cups[7][1], z_top + 55)

# charger + tray
if MODE == "use":
    cx0, cy0, cz0 = 340, 30, 0          # beside the case on the table
else:
    cx0, cy0, cz0 = 0, 0, FL            # in the bay
box("trayfloor", 108, 79, 2, (cx0, cy0, cz0 + 1), TRAY)
for nm, sx, sy, loc in (("tw1", 108, 2.5, (cx0, cy0 - 38.25, cz0 + 9)), ("tw2", 108, 2.5, (cx0, cy0 + 38.25, cz0 + 9)), ("tw3", 2.5, 79, (cx0 - 52.75, cy0, cz0 + 9))):
    box(nm, sx, sy, 18, loc, TRAY)
box("charger", 99, 70, 26, (cx0, cy0, cz0 + 2 + 13), CHG)
ports = []
for i in range(6):
    py = cy0 - 27 + i * 10.8
    box("port%d" % i, 2, 7, 3, (cx0 + 50, py, cz0 + 2 + 13), BLK); ports.append((cx0 + 51, py, cz0 + 15))
anch["charger"] = (cx0, cy0 - 20, cz0 + 28)
anch["tray"] = (cx0 - 30, cy0 - 39, cz0 + 8)

# USB cables: cup top -> back of cup -> grommet -> bay -> cable exit slot -> charger port
for k, (n, (x, y)) in enumerate(sorted(cups.items())):
    gx = x + 54
    if MODE == "use":
        top = z_top - 2 - 10 + 82
        pts = [(x, y, top), (x + 6, y, top + 8), (x + 30, y, top - 5), (gx, y, z_top + 25), (gx, y, z_top + 4), (gx, y, z_ins - 6),
               (gx + 6, y * 0.6, FL + 6), (180, y * 0.25, FL + 8), (191, (k - 2.5) * 2, z_top - 2), (191, (k - 2.5) * 2, z_top + 25),
               (215, (k - 2.5) * 3, H + 18), (250, (k - 2.5) * 4, H + 8), (280, ports[k][1], 40), (ports[k][0] + 25, ports[k][1], ports[k][2] + 6),
               (ports[k][0] + 6, ports[k][1], ports[k][2]), ports[k]]
    else:
        lz = lift
        pts = [(gx, y, z_top + lz + 35), (gx, y, z_top + lz + 4), (gx, y, z_ins + lz - 10), (gx + 10, y * 0.7, FL + 40), (gx + 30, y * 0.5, FL + 14),
               (120, y * 0.4, FL + 10), (80, ports[k][1] + 10, FL + 18), (ports[k][0] + 18, ports[k][1], ports[k][2] + 4), ports[k]]
    curve("usb%d" % n, pts, CAB, 2.0)
    # number label near the cup end and near the charger end
    a = pts[1] if MODE == "use" else pts[0]
    lb = cyl("lab%d" % n, 3.2, 8, (a[0] + 3, a[1], a[2] + 2), LAB, 16); lb.rotation_euler = (0, math.radians(70), 0)
if MODE == "use":
    anch["cable"] = (250, -8, H + 8)
    anch["label"] = (cups[5][0] + 9, cups[5][1], z_top + 80 + 2)
    for i, z in enumerate((FL + 7,)):
        pass
# velcro ties on the cable bundle (in the bay and at the exit)
vz = FL + 8 if MODE == "use" else FL + 16
for i, (vx, vy) in enumerate(((175, 0), (120, 0))):
    t_ = torus("velcro%d" % i, 9 if MODE == "use" else 11, 1.6, (vx if MODE == "use" else vx - 20, vy, vz), VEL); t_.rotation_euler = (0, math.radians(90), 0)
anch["velcro"] = (155, 0, vz)

# power strip, charger mains cord, wall cord
px, py = 360, -150
if MODE == "use":
  box("strip", 160, 48, 36, (px, py, 18), STRIP)
  box("switch", 18, 26, 6, (px - 62, py, 38), RED)
  for i in range(3):
    cyl("sock%d" % i, 11, 1, (px - 25 + i * 40, py, 36.6), mat("grey", (0.6, 0.6, 0.6)))
if MODE == "use":
    curve("mains_chg", [(cx0 - 50, cy0, 12), (cx0 - 80, cy0 - 40, 8), (px - 25, py + 60, 30), (px - 25, py, 40)], BLK, 2.6)
else:
    curve("mains_chg", [(cx0 - 50, cy0, FL + 12), (cx0 - 120, cy0 - 30, FL + 10), (-200, -120, FL + 10), (-215, -120, FL + 20)], BLK, 2.6)
if MODE == "use":
  curve("mains_wall", [(px + 80, py, 18), (px + 140, py - 10, 4), (px + 260, py - 120, 4)], BLK, 3.2)
  anch["strip"] = (px - 62, py, 40)
  anch["wall"] = (px + 250, py - 115, 4)
anch["case"] = (-180, -W / 2, 60)
anch["mainsgrom"] = (-L / 2, -120, FL + 20) if MODE == "open" else None

# camera + light
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = 1080 if MODE == "use" else 960; cam.data.clip_end = 20000
tgt = Vector((95, -10, 60)) if MODE == "use" else Vector((0, 20, 120))
cam.location = tgt + Vector((900, -1300, 1050)) if MODE == "use" else tgt + Vector((700, -1100, 1350))
d = bpy.data.objects.new("tgt", None); sc.collection.objects.link(d); d.location = tgt
c = cam.constraints.new("TRACK_TO"); c.target = d; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
sc.render.engine = "BLENDER_WORKBENCH"
sh = sc.display.shading
sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.cavity_type = "BOTH"; sh.show_object_outline = True
sh.object_outline_color = (0.1, 0.1, 0.1); sh.show_shadows = True; sh.shadow_intensity = 0.35
sc.render.resolution_x, sc.render.resolution_y = 2000, 1300
sc.render.film_transparent = False
sc.view_settings.view_transform = 'Standard'
sc.world = bpy.data.worlds.new("w"); sc.world.color = (1, 1, 1)
sc.render.filepath = OUT
bpy.context.view_layer.update()
out = {}
for k, v in anch.items():
    if v is None: continue
    p = world_to_camera_view(sc, cam, Vector(v)); out[k] = (p.x, 1 - p.y)
json.dump(out, open(ANCH, "w"))
bpy.ops.render.render(write_still=True)
