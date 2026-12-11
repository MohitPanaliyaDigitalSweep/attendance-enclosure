# Blender 5.0 | Attendance enclosure - script design, clean front (mm). Run via Blender MCP.
# Front face: ONLY the display window and fingerprint hole are cut into it.
import bpy, math, os
from mathutils import Quaternion
W,H,D,R=118,120,36,8
WALL=2.8
LCD_X,LCD_Y=-22,0
LCD_PCB_W,LCD_PCB_H=50,86
LCD_W,LCD_H=44.2,58.6
SENSOR_X,SENSOR_Y=32,0
SENSOR_W,SENSOR_H=24,48
SENSOR_DEPTH=23
WIN_W,WIN_H=20.6,44.7
CLEAR=.35
if bpy.context.object is not None and bpy.context.object.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for _o in list(bpy.data.objects): bpy.data.objects.remove(_o,do_unlink=True)
for _c in list(bpy.data.collections): bpy.data.collections.remove(_c)
for _m in list(bpy.data.meshes):
    if _m.users==0: bpy.data.meshes.remove(_m)
for _cu in list(bpy.data.curves):
    if _cu.users==0: bpy.data.curves.remove(_cu)
for _mt in list(bpy.data.materials):
    if _mt.users==0: bpy.data.materials.remove(_mt)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'; scene.unit_settings.scale_length=.001; scene.unit_settings.length_unit='MILLIMETERS'
def mat(name,c):
 m=bpy.data.materials.new(name); m.diffuse_color=(*c,1); m.use_nodes=True
 bsdf=m.node_tree.nodes.get('Principled BSDF')
 if bsdf: bsdf.inputs['Base Color'].default_value=(*c,1)
 return m
shell=mat('Matte graphite',(.075,.08,.085)); black=mat('Black sensor',(.018,.02,.023)); glass=mat('Display',(.025,.065,.13)); optic=mat('Optical glass',(.16,.18,.19)); pcb=mat('PCB reference',(.35,.04,.04))
def block(name,x,y,z,w,h,d,m=None):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z)); o=bpy.context.object; o.name=name; o.dimensions=(w,h,d); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if m:o.data.materials.append(m)
 return o
def rounded(name,w,h,z0,z1,r,m=None,x=0,y=0):
 pts=[]
 for cx,cy,a in [(w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)]:
  for i in range(13):
   t=math.radians(a+i*90/12); pts.append((x+cx+r*math.cos(t),y+cy+r*math.sin(t)))
 n=len(pts); mesh=bpy.data.meshes.new(name); mesh.from_pydata([(a,b,z) for z in (z0,z1) for a,b in pts],[],[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]); mesh.update(); o=bpy.data.objects.new(name,mesh); scene.collection.objects.link(o)
 if m:o.data.materials.append(m)
 return o
def boolean(o,c,op='DIFFERENCE'):
 bpy.context.view_layer.objects.active=o; mod=o.modifiers.new(op,'BOOLEAN'); mod.operation=op; mod.solver='EXACT'; mod.object=c; bpy.ops.object.modifier_apply(modifier=mod.name); bpy.data.objects.remove(c,do_unlink=True)
def cyl(name,x,y,z,r,d):
 bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=d,location=(x,y,z)); o=bpy.context.object;o.name=name;return o
front=rounded('PRINT - front shell',W,H,0,D,R,shell)
boolean(front,rounded('cavity',W-2*WALL,H-2*WALL,-1,D-3,R-WALL))
boolean(front,block('LCD window 44.2x58.6',LCD_X,LCD_Y+2.85,32,LCD_W,LCD_H,10))
boolean(front,block('LCD glass pocket seat',LCD_X,LCD_Y+3.25,33.9,50.7,67.7,1.8))
# R307 pocket: 20.6x44.7 chamber open at the bottom (insert from below), only a wide 30x26 finger hole in the front panel at the top end.
boolean(front,block('R307 pocket outer',SENSOR_X,SENSOR_Y,20,32,56,28),'UNION')
boolean(front,block('R307 chamber open bottom',SENSOR_X,SENSOR_Y,19,WIN_W,WIN_H,28))
boolean(front,block('R307 finger hole 30x26',SENSOR_X,SENSOR_Y+9.35,32,30,26,10))
boolean(front,block('R307 mouth counterbore',SENSOR_X,SENSOR_Y+9.35,21,30,26,32))
for bx in (SENSOR_X-19,SENSOR_X+19):
 boolean(front,cyl('R307 clamp boss',bx,SENSOR_Y+14,16.75,2.8,33.5),'UNION')
 boolean(front,cyl('R307 clamp pilot',bx,SENSOR_Y+14,5,1.3,12))
for x in (-44,0):
 for y in (-33.5,40):
  boolean(front,cyl('Display boss',x,y,28.5,2.6,9.5),'UNION')
  boolean(front,cyl('Display pilot',x,y,27,1.4,10))
back=rounded('PRINT - rear cover',W,H,-3,0,R,shell)
for x in (-50,50):
 for y in (-50,50):
  boolean(front,cyl('boss',x,y,(D-2)/2,3.6,D-2),'UNION')
  boolean(front,cyl('M3 pilot',x,y,4,1.25,10))
  boolean(back,cyl('M3 clearance',x,y,-1.5,1.65,5))
for ry in (-40.7,-15.3):
 boolean(back,block('ESP32 pin rail',-22,ry,7,57,2.2,14),'UNION')
 boolean(back,block('ESP32 pin slot',-22,ry,9.5,52,1.3,10))
boolean(back,block('ESP32 side guide L',-22,-43.5,8,40,2,16),'UNION')
boolean(back,block('ESP32 side guide R',-22,-12.5,8,40,2,16),'UNION')
boolean(back,block('ESP32 USB end stop',-55.25,-28,8,1.5,16,16),'UNION')
boolean(back,block('ESP32 jack notch',-55.25,-28,15.5,5,10,7))
boolean(back,block('ESP32 antenna end stop',16,-33.5,8,3,9,16),'UNION')
mock=bpy.data.collections.new('REFERENCE ONLY - do not print');scene.collection.children.link(mock)
def ref(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 mock.objects.link(o)
lcd_pcb=block('LCD PCB 50 x 86',LCD_X,LCD_Y,D-5.85,50,86,1.6,pcb);ref(lcd_pcb)
for hx in (LCD_X-22,LCD_X+22):
 for hy in (LCD_Y-33.5,LCD_Y+40):
  boolean(lcd_pcb,cyl('PCB hole',hx,hy,D-5.85,1.6,4))
ref(block('LCD glass frame 50x67',LCD_X,LCD_Y+3.25,D-3.25,50,67,2.5,glass))
ref(block('LCD bottom header pins',LCD_X,LCD_Y-41.5,25.15,34,2.5,8.4,black))
# R307 sits in the pocket (hole only in the shell); no sensor mock needed for printing.
# ESP32 62.7x27.9 on rear-cover pin rails (no board screws); charging boss+hole in left wall.
boolean(front,block('USB charging boss',-58.5,-28,15.5,4,18,14),'UNION')
boolean(front,block('USB charging hole',-58,-28,15.5,8,9.5,4.5))
esp_mat=mat('ESP32 board reference',(.02,.25,.28))
ref(block('ESP32 board 62.7 x 27.9',-22,-28,14.8,62.7,27.9,1.6,esp_mat))
ref(block('ESP32 micro-USB',-53.95,-28,14.8,1.2,8,3,optic))
clamp=block('PRINT - R307 clamp bar',SENSOR_X,SENSOR_Y+14,4.5,46,12,3,shell)
boolean(clamp,block('clamp pad',SENSOR_X,SENSOR_Y,6.75,18,40,2.5),'UNION')
for bx in (SENSOR_X-19,SENSOR_X+19):
 boolean(clamp,cyl('clamp hole',bx,SENSOR_Y+14,4.5,1.7,8))
boolean(clamp,block('cable notch',SENSOR_X,SENSOR_Y-18,5,11,10,10))
clamp["description"]="R307 rear clamp: presses module against stop lip; 2x M3 holes 38mm apart; lower cable notch"
for _o in list(bpy.data.objects):
    _o.location.z += 3
bpy.ops.object.select_all(action='DESELECT');front.select_set(True);bpy.context.view_layer.objects.active=front
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   s=area.spaces.active;s.region_3d.view_rotation=Quaternion((1,0,0,0));s.region_3d.view_distance=180;s.region_3d.view_location=(0,0,19);s.region_3d.view_perspective='ORTHO';s.shading.color_type='MATERIAL'
path=r"C:\Users\giris\attendance-enclosure\attendance_script.blend"
bpy.ops.wm.save_as_mainfile(filepath=path)
print('Saved:',path)
def export_stl(obj, fpath):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    try:
        bpy.ops.wm.stl_export(filepath=fpath, export_selected_objects=True)
    except Exception:
        bpy.ops.export_mesh.stl(filepath=fpath, use_selection=True)
    bpy.ops.object.select_all(action='DESELECT')
    print('EXPORTED_STL', fpath)
export_stl(front, r"C:\Users\giris\attendance-enclosure\script_front_shell.stl")
export_stl(back, r"C:\Users\giris\attendance-enclosure\script_rear_cover.stl")
export_stl(clamp, r"C:\Users\giris\attendance-enclosure\r307_clamp_bar.stl")
print('OBJECTS', [(o.name, [round(v, 2) for v in o.dimensions]) for o in bpy.data.objects if o.type == 'MESH'])
