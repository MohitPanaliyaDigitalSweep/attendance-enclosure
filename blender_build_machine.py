import bpy
import bmesh
import math
import mathutils
import os

# ESP32 attendance machine - enclosure per technical drawing (all mm, Z up).
# Panel 110 (X) x 145 (Z), depth 56 (Y front->back). Print: front shell panel-down, cover flat.

if bpy.context.object is not None and bpy.context.object.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for block in list(bpy.data.meshes):
    if block.users == 0:
        bpy.data.meshes.remove(block)
for coll in list(bpy.data.collections):
    bpy.data.collections.remove(coll)

scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.length_unit = 'MILLIMETERS'
scene.unit_settings.scale_length = 0.001
scene["units_note"] = "1 Blender unit = 1 mm; all object coordinates and dimensions are millimetres"

print_coll = bpy.data.collections.new("PRINT")
scene.collection.children.link(print_coll)
ref_coll = bpy.data.collections.new("REFERENCE ONLY - do not print")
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


mat_shell = material("Matte graphite", (0.14, 0.16, 0.20), 0.55)
mat_cover = material("Cover slate", (0.20, 0.23, 0.28), 0.55)
mat_red = material("PCB red reference", (0.72, 0.12, 0.11), 0.45)
mat_glass = material("Display glass", (0.04, 0.09, 0.22), 0.15)
mat_sensor = material("R307 black", (0.05, 0.05, 0.06), 0.4)
mat_optic = material("R307 optical glass", (0.55, 0.72, 0.85), 0.1)
mat_esp = material("ESP32 board", (0.06, 0.35, 0.38), 0.5)
mat_silver = material("USB metal", (0.70, 0.70, 0.72), 0.3, 0.9)


def link_to(obj, coll):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll.objects.link(obj)


def _finish(obj, name, mat, coll):
    obj.name = name
    if mat is not None:
        obj.data.materials.append(mat)
    if coll is not None:
        link_to(obj, coll)
    return obj


def box(name, sx, sy, sz, loc, mat=None, coll=None, rot_x=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.dimensions = (sx, sy, sz)
    if rot_x:
        obj.rotation_euler.x = rot_x
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return _finish(obj, name, mat, coll)


def cyl_y(name, r, depth, loc, mat=None, coll=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r, depth=depth, location=loc)
    obj = bpy.context.object
    obj.rotation_euler.x = math.radians(90)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    return _finish(obj, name, mat, coll)


def cyl_z(name, r, depth, loc, mat=None, coll=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r, depth=depth, location=loc)
    return _finish(bpy.context.object, name, mat, coll)


def rounded_prism(name, w, h, r, cx, cz, y0, y1, mat=None, coll=None):
    pts = []
    for ccx, ccz, a0 in [(w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90),
                         (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)]:
        for i in range(13):
            t = math.radians(a0 + i * 90 / 12)
            pts.append((cx + ccx + r * math.cos(t), cz + ccz + r * math.sin(t)))
    n = len(pts)
    verts = [(x, y0, z) for (x, z) in pts] + [(x, y1, z) for (x, z) in pts]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, j + n, i + n))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    if mat is not None:
        obj.data.materials.append(mat)
    if coll is not None:
        link_to(obj, coll)
    return obj


def wedge_yz(name, poly_yz, x0, x1, mat=None, coll=None):
    n = len(poly_yz)
    verts = [(x0, y, z) for (y, z) in poly_yz] + [(x1, y, z) for (y, z) in poly_yz]
    faces = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, j + n, i + n))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    if mat is not None:
        obj.data.materials.append(mat)
    if coll is not None:
        link_to(obj, coll)
    return obj


def boolean_apply(target, cutter, operation):
    mod = target.modifiers.new("bool", 'BOOLEAN')
    mod.operation = operation
    mod.solver = 'EXACT'
    mod.object = cutter
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def union(target, cutter):
    boolean_apply(target, cutter, 'UNION')


def subtract(target, cutter):
    boolean_apply(target, cutter, 'DIFFERENCE')


disp_holes = [(-35, -19.5), (-35, 57), (9, -19.5), (9, 57)]
corner_screws = [(-47.75, -65.25), (47.75, -65.25), (-47.75, 65.25), (47.75, 65.25)]
esp_posts = [(-40, 18), (-40, 38), (7, 18), (7, 38)]

# ---- Front shell: panel + perimeter walls, open back (Y 0..53, panel Y 0..3) ----
shell = rounded_prism("PRINT - front shell", 110, 145, 6, 0, 0, 0, 53, mat_shell, print_coll)
subtract(shell, rounded_prism("_cavity", 104, 139, 3, 0, 0, 3, 54))
subtract(shell, box("_display_window", 46, 6, 67, (-13, 1.5, 20)))
subtract(shell, box("_r307_opening", 19, 6, 23, (29.5, 1.5, -1)))
for x, z in disp_holes:
    subtract(shell, cyl_y("_disp_clearance", 1.7, 6, (x, 1.5, z)))
for x, z in corner_screws:
    subtract(shell, cyl_y("_panel_hole", 1.7, 6, (x, 1.5, z)))
for x, z in disp_holes:
    union(shell, cyl_y("_display_boss", 3.0, 7.9, (x, 6.45, z)))
for x, z in disp_holes:
    subtract(shell, cyl_y("_display_pilot", 1.3, 10, (x, 6, z)))
for x, z in corner_screws:
    union(shell, cyl_y("_cover_boss", 4.5, 8.5, (x, 48.75, z)))
for x, z in corner_screws:
    subtract(shell, cyl_y("_cover_pilot", 1.3, 10, (x, 48, z)))

# R307 cradle: two support plates + ledge + back stop (module rests at Z=-12.5)
union(shell, box("_cradle_left", 3, 41, 55.5, (18.5, 23.5, -41.75)))
union(shell, box("_cradle_right", 3, 41, 55.5, (40.5, 23.5, -41.75)))
union(shell, box("_cradle_ledge", 25, 41, 3, (29.5, 23.5, -14)))
union(shell, box("_cradle_backstop", 25, 3, 8, (29.5, 45.5, -11.5)))

# ESP32 tray: two fins + plate + standoffs, USB slot in left wall
union(shell, box("_esp_fin_L", 3, 41, 8.5, (-45.5, 23.5, -65.25)))
union(shell, box("_esp_fin_R", 3, 41, 8.5, (12.5, 23.5, -65.25)))
union(shell, box("_esp_plate", 61, 32, 3, (-16.5, 28, -61.5)))
for x, y in esp_posts:
    union(shell, cyl_z("_esp_standoff", 3.0, 3, (x, y, -59.5)))
for x, y in esp_posts:
    subtract(shell, cyl_z("_esp_pilot", 1.3, 5, (x, y, -59)))
subtract(shell, box("_usb_slot", 8, 12, 8, (-53.5, 28, -56)))

shell["description"] = "PRINT panel-down. 110x145x56mm, 3mm panel/walls. Display window 46x67, R307 opening 19x23, integral display bosses, R307 cradle ledge at Z=-12.5, ESP32 tray at Z=-60"

# ---- Rear cover ----
cover = rounded_prism("PRINT - rear cover", 110, 145, 6, 0, 0, 53, 56, mat_cover, print_coll)
for x, z in corner_screws:
    subtract(cover, cyl_y("_cover_hole", 1.7, 6, (x, 54.5, z)))
for z in (35, 47, 59):
    subtract(cover, box("_vent", 64, 6, 5, (0, 54.5, z)))
cover["description"] = "PRINT flat. 110x145x3mm rear cover, 4x M3.4 holes into shell bosses, 3 vent slots"

# ---- Reference components (fit check only) ----
pcb = box("LCD PCB 50x86", 50, 1.6, 86, (-13, 11.2, 17.5), mat_red, ref_coll)
for x, z in disp_holes:
    subtract(pcb, cyl_y("_pcb_hole", 2.0, 4, (x, 11.2, z)))
glass = box("LCD active glass 46x67", 46, 2.5, 67, (-13, 9.15, 20), mat_glass, ref_coll)
r307 = wedge_yz("R307 module 19x45x23", [(3, -12.5), (20.3, 10.5), (48, 10.5), (48, -12.5)],
                20, 39, mat_sensor, ref_coll)
optic_glass = box("R307 optical glass 19x25", 19, 25, 0.8, (29.5, 11.29, -0.73),
                  mat_optic, ref_coll, rot_x=math.radians(53.06))
esp = box("ESP32 board 55x28", 55, 28, 3, (-16.5, 28, -56.5), mat_esp, ref_coll)
usb = box("ESP32 micro-USB", 8, 8, 5, (-48, 28, -56.5), mat_silver, ref_coll)
wroom = box("ESP32-WROOM module", 18, 18, 3, (-24, 28, -53.5), mat_sensor, ref_coll)

for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        space = area.spaces.active
        space.region_3d.view_location = (0.0, 28.0, 0.0)
        space.region_3d.view_distance = 280.0
        space.region_3d.view_rotation = mathutils.Euler(
            (math.radians(62), 0.0, math.radians(38)), 'XYZ'
        ).to_quaternion()
        space.shading.type = 'MATERIAL'

out_dir = r"C:\Users\giris\attendance-enclosure"
blend_path = os.path.join(out_dir, "attendance_machine.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print("SAVED_BLEND", blend_path)


def export_stl(obj, path):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    try:
        bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True)
    except Exception:
        bpy.ops.export_mesh.stl(filepath=path, use_selection=True)
    bpy.ops.object.select_all(action='DESELECT')
    print("EXPORTED_STL", path)


export_stl(shell, os.path.join(out_dir, "front_shell.stl"))
export_stl(cover, os.path.join(out_dir, "rear_cover.stl"))
print("OBJECTS", [(o.name, [round(v, 2) for v in o.dimensions]) for o in bpy.data.objects if o.type == 'MESH'])
