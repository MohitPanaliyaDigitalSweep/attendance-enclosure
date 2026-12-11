import bpy
import math
import mathutils

if bpy.context.object is not None and bpy.context.object.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for block in list(bpy.data.meshes):
    if block.users == 0:
        bpy.data.meshes.remove(block)

scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.length_unit = 'MILLIMETERS'
scene.unit_settings.scale_length = 0.001
scene["units_note"] = "1 Blender unit = 1 mm; all object coordinates and dimensions are millimetres"

print_coll = bpy.data.collections.new("Print_Parts")
scene.collection.children.link(print_coll)
ref_coll = bpy.data.collections.new("Reference_Components")
scene.collection.children.link(ref_coll)


def material(name, color, roughness=0.5, metallic=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (color[0], color[1], color[2], 1.0)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    return m


mat_charcoal = material("PLA_charcoal", (0.16, 0.18, 0.22), 0.55)
mat_slate = material("PLA_slate", (0.24, 0.28, 0.34), 0.55)
mat_red = material("TFT_module_red", (0.72, 0.12, 0.11), 0.45)
mat_sensor = material("R307_sensor", (0.08, 0.09, 0.11), 0.35)
mat_window = material("R307_window", (0.35, 0.75, 0.9), 0.2)
mat_esp = material("ESP32_devkit", (0.06, 0.35, 0.38), 0.5)


def link_to(obj, coll):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll.objects.link(obj)


def box(name, sx, sy, sz, loc, mat=None, coll=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat is not None:
        obj.data.materials.append(mat)
    if coll is not None:
        link_to(obj, coll)
    return obj


def cyl(name, r, h, loc, mat=None, coll=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=r, depth=h, location=loc)
    obj = bpy.context.object
    obj.name = name
    if mat is not None:
        obj.data.materials.append(mat)
    if coll is not None:
        link_to(obj, coll)
    return obj


def boolean_apply(target, cutter, operation):
    mod = target.modifiers.new("bool", 'BOOLEAN')
    mod.operation = operation
    mod.object = cutter
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def union(target, cutter):
    boolean_apply(target, cutter, 'UNION')


def subtract(target, cutter):
    boolean_apply(target, cutter, 'DIFFERENCE')


corners = [(6, 6), (114, 6), (6, 99), (114, 99)]
disp_bosses = [(11, 11.5), (57, 11.5), (11, 93.5), (57, 93.5)]
esp_bosses = [(14, 43), (58, 43), (14, 62), (58, 62)]
sensor_posts = [(68, 46), (100, 46), (68, 59), (100, 59)]

base = box("base", 120, 105, 41, (60, 52.5, 20.5), mat_charcoal, print_coll)
subtract(base, box("_cavity", 114, 99, 40, (60, 52.5, 23)))
for x, y in corners:
    union(base, cyl("_corner_post", 4, 38.2, (x, y, 21.9)))
for x, y in disp_bosses:
    union(base, cyl("_display_boss", 3.5, 27.2, (x, y, 16.4)))
for x, y in esp_bosses:
    union(base, cyl("_esp32_standoff", 3, 10.2, (x, y, 7.9)))
for x, y in sensor_posts:
    union(base, cyl("_sensor_support_pillar", 3, 14.1, (x, y, 9.95)))
union(base, box("_sensor_left_rail", 45, 2, 22.2, (87.5, 41.5, 13.9)))
union(base, box("_sensor_right_rail", 45, 2, 22.2, (87.5, 63.5, 13.9)))
union(base, box("_sensor_back_stop", 2, 20, 24.2, (110.5, 52.5, 14.9)))
union(base, box("_sensor_front_lip", 2, 20, 22.2, (63, 52.5, 13.9)))
for x, y in corners:
    subtract(base, cyl("_screw_bore", 1.6, 43, (x, y, 20.5)))
for x, y in disp_bosses:
    subtract(base, cyl("_display_pilot", 1.3, 32, (x, y, 15)))
for x, y in esp_bosses:
    subtract(base, cyl("_esp32_pilot", 1.3, 15, (x, y, 6.5)))
for x, y in sensor_posts:
    subtract(base, cyl("_sensor_pilot", 1.3, 16, (x, y, 9.95)))
subtract(base, box("_cable_slot", 8, 12, 6, (120, 52.5, 11)))

lid = box("lid", 120, 105, 4, (60, 52.5, 43), mat_slate, print_coll)
subtract(lid, box("_display_window", 40, 66, 8, (34, 52.5, 43)))
subtract(lid, box("_sensor_window", 22, 22, 8, (88, 52.5, 43)))
for x, y in corners:
    subtract(lid, cyl("_lid_screw_hole", 1.7, 8, (x, y, 43)))

display_ref = box("display_reference", 50, 86, 10, (34, 52.5, 35), mat_red, ref_coll)
sensor_ref = box("R307_reference", 45, 20, 23, (86.5, 52.5, 28.5), mat_sensor, ref_coll)
for x, y in sensor_posts:
    subtract(sensor_ref, cyl("_sensor_mount_hole", 1.4, 4, (x, y, 18)))
sensor_window = box("R307_window_reference", 22, 16, 0.6, (88, 52.5, 40.3), mat_window, ref_coll)
esp32_ref = box("ESP32_reference", 51.4, 25.4, 13, (36, 52.5, 19.5), mat_esp, ref_coll)

base["description"] = "Printable tray 120x105x41mm, 3mm walls/floor, corner screw pillars, display bosses, ESP32 standoffs, raised R307 cradle with 4 support pillars and guide rails, cable slot"
lid["description"] = "Printable lid 120x105x4mm, 40x66mm display window, 22x22mm sensor window, 4x M3.4 screw holes"
display_ref["description"] = "Fit reference only: TFT touch display 50x86x10mm, 67mm active height, 4mm corner holes"
sensor_ref["description"] = "Fit reference only: R307 envelope 45x20x23mm, sits on 4 pillars at z=17, window at z=40 under lid opening"
sensor_window["description"] = "Fit reference only: R307 optical window 22x16mm aligned with the lid cutout"
esp32_ref["description"] = "Fit reference only: ESP32 DevKit 51.4x25.4x13mm"

for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        space = area.spaces.active
        space.region_3d.view_location = (60.0, 52.5, 20.0)
        space.region_3d.view_distance = 230.0
        space.region_3d.view_rotation = mathutils.Euler(
            (math.radians(55), 0.0, math.radians(45)), 'XYZ'
        ).to_quaternion()
        space.shading.type = 'MATERIAL'

out_path = r"C:\Users\giris\attendance-enclosure\attendance_enclosure.blend"
bpy.ops.wm.save_as_mainfile(filepath=out_path)
print("SAVED_BLEND", out_path)
print("OBJECTS", [(o.name, [round(v, 2) for v in o.dimensions]) for o in bpy.data.objects if o.type == 'MESH'])
