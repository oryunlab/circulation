import bpy, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
PLATE, FOOT, CUP, OUT = a
import importlib.util
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mat(n, c):
    m = bpy.data.materials.new(n); m.diffuse_color = (*c, 1); return m
PL, CU, FT = mat("pl", (0.16, 0.16, 0.18)), mat("cu", (0.93, 0.93, 0.9)), mat("ft", (0.45, 0.45, 0.47))
def imp(p, loc, m, rot=0):
    bpy.ops.wm.stl_import(filepath=p); o = bpy.context.selected_objects[0]
    o.location = loc; o.rotation_euler[2] = rot; o.data.materials.append(m)
    bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_auto_smooth(angle=math.radians(30)); return o
R = 106 / math.sqrt(3); H = 32
for k, sx in enumerate((-110, 110)):
    rot = 0 if k == 0 else math.pi
    imp(PLATE, (sx, 0, H), PL, rot)
    for ang in (270, 30, 150):
        aa = math.radians(ang) + rot
        imp(FOOT, (sx + 64 * math.cos(aa), 64 * math.sin(aa), 0), FT)
    for ang in (90, 210, 330):
        aa = math.radians(ang) + rot
        imp(CUP, (sx + R * math.cos(aa), R * math.sin(aa), H + 8 - 2.5 - 10), CU)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = 560; cam.data.clip_end = 20000
tgt = Vector((0, 0, 50)); cam.location = tgt + Vector((500, -900, 800))
d = bpy.data.objects.new("t", None); sc.collection.objects.link(d); d.location = tgt
c = cam.constraints.new("TRACK_TO"); c.target = d; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading
sh.light = "STUDIO"; sh.color_type = "MATERIAL"; sh.show_cavity = True; sh.show_object_outline = True; sh.show_shadows = True; sh.shadow_intensity = .35
sc.render.resolution_x, sc.render.resolution_y = 1800, 1100; sc.view_settings.view_transform = 'Standard'
sc.world = bpy.data.worlds.new("w"); sc.world.color = (1, 1, 1); sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
