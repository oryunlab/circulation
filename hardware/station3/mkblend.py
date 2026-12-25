import bpy, sys, math
a = sys.argv[sys.argv.index("--") + 1:]; PLATE, FOOT, CUP, GLOW, OUT = a
bpy.ops.wm.read_factory_settings(use_empty=True)
R = 54
def imp(p, loc, name):
    bpy.ops.wm.stl_import(filepath=p); o = bpy.context.selected_objects[0]; o.location = loc; o.name = name
    bpy.context.view_layer.objects.active = o; bpy.ops.object.shade_auto_smooth(angle=math.radians(30)); return o
imp(PLATE, (0, 0, 32), "plate")
g = imp(GLOW, (0, 0, 32), "glow loop (cast)"); m = bpy.data.materials.new("glow"); m.diffuse_color = (0.55, 0.3, 1, 1); g.data.materials.append(m)
for i, ang in enumerate((270, 30, 150)):
    imp(FOOT, (80 * math.cos(math.radians(ang)), 80 * math.sin(math.radians(ang)), 0), "foot%d" % (i + 1))
for n, ang in zip((5, 6, 7), (90, 210, 330)):
    imp(CUP, (R * math.cos(math.radians(ang)), R * math.sin(math.radians(ang)), 40 - 2.5 - 10), "cup%d (reference)" % n)
sc = bpy.context.scene; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
for area in []: pass
bpy.ops.wm.save_as_mainfile(filepath=OUT)
