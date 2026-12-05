"""Future / Laboratory 01: original low-poly scene, including animated monitor geometry.
Run: blender -b -t 5 -P build_lab.py -- /path/to/output
"""
import bpy
import math
import json
import random
import sys
from pathlib import Path
from mathutils import Vector
from math import sin, cos, pi

out = Path(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else Path.cwd()
out.mkdir(parents=True, exist_ok=True)
random.seed(24)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene

def rgb(h):
    def linear(v):
        return v/12.92 if v < .04045 else ((v+.055)/1.055)**2.4
    return tuple(linear(int(h[i:i+2], 16)/255) for i in (0,2,4))+(1.0,)

def material(name, color, rough=.7, emission=0, metallic=0):
    m=bpy.data.materials.new(name)
    c=rgb(color)
    m.diffuse_color=c
    m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=c
    p.inputs["Roughness"].default_value=rough
    p.inputs["Metallic"].default_value=metallic
    if emission:
        p.inputs["Emission Color"].default_value=c
        p.inputs["Emission Strength"].default_value=emission
    return m

white=material("Ceramic ivory", "E5F2F9")
ice=material("Pale ice", "A8D0E0")
floor=material("Ice blue floor", "83B6D2")
flooralt=material("Light tile", "A3CEE7")
navy=material("Graphite navy", "20354B", .6)
steel=material("Satin metal", "50758E", .45, metallic=.25)
screen=material("Display background", "075D78", .5, .25)
cyan=material("Cyan display pixels", "52F4F1", .4, 1.25)
blue=material("Light strip ocean", "249FD3", .4, .6)
rose=material("Magenta accent", "ED63B4", .4, .65)
amber=material("Status amber", "FFAC4A", .5, .5)
leaf=material("Leaf jade", "177F83")
leaf2=material("Leaf teal", "38AA9A")
soil=material("Pot soil", "284B56")
dark=material("Seat dark", "354A63", .8)
background=material("Backdrop", "56738A",.85)
static=[]; animated=[]
def tag(obj, name, mat=None, dyn=False, export=True):
    obj.name=name
    if mat is not None: obj.data.materials.append(mat)
    if export:
        (animated if dyn else static).append(obj)
    return obj

def box(name, at, dims, mat, rot=0, dyn=False, export=True):
    bpy.ops.mesh.primitive_cube_add(size=1, location=at, rotation=(0,0,rot))
    o=bpy.context.object
    o.dimensions=dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return tag(o,name,mat,dyn,export)

def cylinder(name, at, radius, depth, mat, n=12, top=None, dyn=False, rot=(0,0,0), export=True):
    if top is None: top=radius
    bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=radius, radius2=top, depth=depth, location=at, rotation=rot)
    return tag(bpy.context.object,name,mat,dyn,export)

def ring(name, at, radius, thickness, mat, segments=24, dyn=False, rotation=(0,0,0)):
    # Lightweight square-profile annulus; no bevels or high-poly torus.
    verts=[]; faces=[]
    for z in (-thickness/2,thickness/2):
        for r in (radius-thickness/2,radius+thickness/2):
            for i in range(segments):
                a=i*2*pi/segments
                verts.append((r*cos(a),r*sin(a),z))
    for i in range(segments):
        j=(i+1)%segments
        faces.extend([(i,j,2*segments+j,2*segments+i),
                      (segments+i,3*segments+i,3*segments+j,segments+j),
                      (i,segments+i,segments+j,j),
                      (2*segments+i,2*segments+j,3*segments+j,3*segments+i)])
    mesh=bpy.data.meshes.new(name); mesh.from_pydata(verts,[],faces); mesh.update()
    o=bpy.data.objects.new(name,mesh); bpy.context.collection.objects.link(o)
    o.location=at; o.rotation_euler=rotation
    return tag(o,name,mat,dyn)

def slab(name, points, bottom, top, mat):
    n=len(points)
    verts=[(x,y,z) for z in (bottom,top) for x,y in points]
    faces=[tuple(range(n-1,-1,-1)), tuple(range(n,2*n))]
    for i in range(n): faces.append((i,(i+1)%n,(i+1)%n+n,i+n))
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces);me.update()
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    return tag(o,name,mat)

def beam(name, a,b,w,h,mat):
    a,b=Vector(a),Vector(b); mid=(a+b)*.5; d=b-a
    return box(name,mid,(d.length,w,h),mat,math.atan2(d.y,d.x))

def upright_line(name, a, b, width,mat,dyn=False):
    a=Vector(a); b=Vector(b); d=b-a
    o=box(name,(a+b)*.5,(width,width,d.length),mat,dyn=dyn)
    o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    return o

def loc_for(origin, x,y,z, angle):
    return (origin[0]+x*cos(angle)-y*sin(angle),origin[1]+x*sin(angle)+y*cos(angle),origin[2]+z)

# A broad asymmetrical octagonal hub, unlike the reference corridor.
outline=[(-5.9,-3.6),(-4.45,-5.05),(4.1,-5.05),(6.0,-3.25),(6.0,3.3),(4.55,4.8),(-4.4,4.8),(-5.9,3.25)]
slab("Base foundation",outline,-.48,-.28,navy)
slab("White shell",[(x*.998,y*.998) for x,y in outline],-.28,-.075,white)
slab("Walkable floor",[(x*.972,y*.972) for x,y in outline],-.075,.00,floor)
# Patterned floor tiles: broad unobstructed central walkable area.
for x in range(-4,5):
    for y in range(-3,4):
        box("Floor panel", (x*1.09,y*1.15,.012),(1.065,1.125,.024), flooralt if (x+y)%4==0 else floor)
# Circuit insets around the room, not central corridor rails.
loop=[(-5.35,-3.25),(-4.05,-4.5),(3.9,-4.5),(5.45,-3.0),(5.45,3.05),(4.25,4.2),(-4.15,4.2),(-5.35,3.05)]
for a,b in zip(loop,loop[1:]+loop[:1]):
    beam("Floor routing line",(a[0],a[1],.035),(b[0],b[1],.035),.10,.025,blue)
# Accents along north and west shell only; cutaway front for gameplay camera.
for a,b in zip(outline[4:],outline[5:]):
    beam("Wall base",(*a,.19),(*b,.19),.35,.38,white)
for a,b in [(outline[6],outline[7]),(outline[7],outline[0])]:
    beam("Wall base",(*a,.19),(*b,.19),.35,.38,white)
# Back wall sections, white structural paneling, window-like luminous panels.
box("Rear wall", (0,4.69,1.40),(8.65,.27,2.52),ice)
box("Rear coping",(0,4.69,2.73),(8.85,.45,.22),white)
box("Rear plinth",(0,4.50,.30),(8.80,.40,.48),white)
for x in (-4.15,-2.05,.05,2.15,4.2):
    box("Rear rib",(x,4.48,1.44),(.20,.40,2.52),white)
# West cutaway with display racks and lighting.
box("West wall",(-5.77,.37,1.34),(.28,5.70,2.37),ice)
box("West wall coping",(-5.77,.37,2.63),(.47,5.85,.20),white)
for y in (-2.3,-.35,1.6,3.0):
    box("West wall structural rib",(-5.56,y,1.35),(.42,.20,2.45),white)
# Horizontal illuminated strips.
box("Rear cyan light",(0,4.47,2.43),(8.05,.07,.09),cyan)
box("West pink light",(-5.55,.37,2.33),(.07,5.16,.085),rose)
# Angled rear corner braces
for a,b in [(outline[5],outline[4]),(outline[6],outline[7])]:
    beam("Angular rear infill",(*a,1.35),(*b,1.35),.28,2.52,ice)
    beam("Angular rear coping",(*a,2.66),(*b,2.66),.48,.2,white)
# Right wall cutaway low lip making entire play area visible.
for a,b in [(outline[3],outline[4]),(outline[0],outline[1]),(outline[1],(-1.20,-5.05)),((.65,-5.05),outline[2]),(outline[2],outline[3])]:
    beam("Perimeter safety shell",(*a,.20),(*b,.20),.28,.40,white)

# Wide research screens arranged on the north wall in asymmetric pair + data rack.
def display(name, origin, width,height,angle=0):
    def b(n,x,y,z,dims,mat,dyn=False):
        return box(name+" "+n,loc_for(origin,x,y,z,angle),dims,mat,angle,dyn)
    # Screen front points south (negative local Y).
    b("housing",0,0,0,(width+.13,.20,height+.13),navy)
    b("glass",0,-.112,0,(width,.035,height),screen)
    b("top line",0,-.137,height*.40,(width*.88,.026,.045),cyan)
    b("divider",-width*.18,-.138,-.04,(.021,.025,height*.65),blue)
    for j in range(4):
        b("readout", -width*.29,-.140,-height*.25+j*height*.12,(width*(.14+(j%3)*.045),.028,.028), cyan)
    for i in range(6):
        hh=(.13+.045*((i*3)%5))*height
        b("bar",width*(.03+i*.067),-.141,-height*.30+hh*.5,(width*.044,.028,hh),cyan if i!=2 else rose)
    scan=b("animated sweep",0,-.163,-height*.35,(width*.83,.024,.026),rose,True)
    for f,z in [(1,-height*.35),(24,height*.32),(25,-height*.35),(48,height*.32),(49,-height*.35),(72,height*.32)]:
        scan.location=loc_for(origin,0,-.163,z,angle)
        scan.keyframe_insert(data_path="location",frame=f)
    for fc in scan.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation='LINEAR'
    return scan

display("Timeline monitor A",(-1.03,4.40,1.62),2.50,1.31)
display("Timeline monitor B",(2.50,4.40,1.62),2.25,1.31)
# Additional narrow wall data rack
for i in range(5):
    y=-1.95+i*.86
    box("Server housing",(-5.22,y,.95),(.62,.69,1.78),navy)
    box("Server fascia",(-4.89,y,.95),(.034,.52,1.63),steel)
    for j in range(4):
        box("Server slot",(-4.86,y,.45+j*.30),(.024,.37,.095),screen)
        box("Server status",(-4.835,y+.16,.45+j*.30),(.02,.04,.031),cyan if (j+i)%4 else amber)

# Original angular command island at back-left, clear route around it.
box("Command island body",(-1.85,2.45,.48),(3.7,1.05,.92),navy)
box("Command island cap",(-1.85,2.45,.99),(3.95,1.22,.16),white)
box("Console control inlay",(-1.85,2.35,1.082),(3.47,.77,.035),steel)
for j,x in enumerate((-3.16,-1.85,-.54)):
    box("Console screen stand",(x,2.68,1.27),(.24,.23,.36),navy)
    display("Console terminal "+str(j+1),(x,2.72,1.55),.96,.52)
    box("Console keypad",(x,2.14,1.114),(.65,.24,.034),navy)
    for k in range(5):
        box("Key LED", (x-.22+k*.105,2.14,1.139),(.071,.075,.014),cyan if k!=4 else rose)
# Low-poly stools to give scale 
for x in (-3.16,-1.85,-.54):
    cylinder("Chair foot",(x,1.44,.075),.32,.12,navy,n=8)
    cylinder("Chair stem",(x,1.44,.32),.09,.42,steel,n=8)
    box("Chair seat",(x,1.44,.58),(.59,.54,.15),dark)
    box("Chair backrest",(x,1.17,.82),(.59,.13,.48),dark)
# Original temporal analyzer on the east side. Compact hexagonal plinth with floating polyhedron.
cx,cy=2.57,.52
cylinder("Analyzer lower deck",(cx,cy,.12),1.34,.24,navy,n=12)
cylinder("Analyzer white upper deck",(cx,cy,.27),1.30,.14,white,n=12)
ring("Analyzer deck ring",(cx,cy,.368),1.09,.065,cyan)
cylinder("Analyzer central emitter",(cx,cy,.55),.40,.44,steel,n=10,top=.55)
cylinder("Emitter lens",(cx,cy,.80),.43,.075,cyan,n=10)
# Rotating, two-axis holo rings and low-poly icosahedron.
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.45,location=(cx,cy,1.52))
core=tag(bpy.context.object,"Animated temporal crystal",cyan,True)
r1=ring("Animated analyzer armillary 1",(cx,cy,1.52),.74,.055,rose,24,True,(pi/2,0,.25))
r2=ring("Animated analyzer armillary 2",(cx,cy,1.52),.83,.055,cyan,24,True,(.25,pi/2,0))
for obj in (core,r1,r2):
    initial=tuple(obj.rotation_euler)
    for f,v in [(1,0),(72,2*pi)]:
        obj.rotation_euler=(initial[0]+v*(1 if obj==r2 else .5),initial[1]+v*.3,initial[2]+v)
        obj.keyframe_insert(data_path="rotation_euler",frame=f)
    for fc in obj.animation_data.action.fcurves:
        for k in fc.keyframe_points:k.interpolation='LINEAR'
for f,z in [(1,1.49),(36,1.65),(72,1.49)]:
    core.location.z=z;core.keyframe_insert(data_path="location",frame=f)
# 3 small navigation pedestals
for j,a in enumerate((.25,2.34,4.45)):
    x=cx+1.15*cos(a); y=cy+1.15*sin(a)
    cylinder("Analyzer post",(x,y,.55),.14,.54,steel,n=8)
    cylinder("Analyzer post lamp",(x,y,.85),.16,.09,cyan,n=8)

# Two independent interactive stations along east and southwest, no copied furniture.
def kiosk(name,x,y,angle):
    def b(n,xx,yy,z,dims,mat):
        return box(name+" "+n,loc_for((x,y,0),xx,yy,z,angle),dims,mat,angle)
    b("plinth",0,0,.12,(.94,.84,.24),navy)
    b("column",0,0,.62,(.64,.64,1.0),white)
    b("accent",0,-.331,.50,(.36,.02,.58),blue)
    display(name,loc_for((x,y,0),0,.08,1.32,angle),.90,.67,angle)
kiosk("East archive",4.70,2.50,-pi/2)
kiosk("Entry control",-4.0,-2.65,pi/7)
# Original balcony planting beds: white angular pots and succulent-shaped plants.
def plant(name,x,y):
    cylinder(name+" pot",(x,y,.30),.48,.55,white,n=8,top=.61)
    cylinder(name+" rim",(x,y,.60),.62,.10,rose,n=8)
    cylinder(name+" soil",(x,y,.66),.52,.045,soil,n=8)
    for j in range(9):
        a=j*2*pi/9+.3
        origin=(x+.14*cos(a),y+.14*sin(a),.65)
        tip=(x+(.37+.07*(j%3))*cos(a),y+(.37+.07*(j%3))*sin(a),1.16+(j%3)*.13)
        # stylized tapered blade, built from two triangular quads.
        side=Vector((-sin(a),cos(a),0))*.13
        mid=(Vector(origin)+Vector(tip))*.5+Vector((0,0,.12))
        verts=[tuple(origin),tuple(mid+side),tip,tuple(mid-side),tuple(mid+Vector((0,0,.10)))]
        faces=[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(0,3,2,1)]
        mesh=bpy.data.meshes.new("Blade");mesh.from_pydata(verts,[],faces);mesh.update()
        o=bpy.data.objects.new(name+" sculpted leaf",mesh);bpy.context.collection.objects.link(o)
        tag(o,o.name,leaf if j%2==0 else leaf2)
plant("Botanical module A",-4.48,3.33)
plant("Botanical module B",4.82,-2.50)
plant("Botanical module C",4.25,3.70)
# Low stepped entry threshold
box("Entry landing",(-.25,-5.02,-.06),(1.84,.62,.24),white)
box("Entry marker strip",(-.25,-4.79,.078),(1.44,.12,.035),rose)
# Spawn area visual marker, discreet pad in original design (no replicated player asset).
sp=(-.25,-3.54,.047)
ring("Spawn pad",(sp[0],sp[1],sp[2]),.48,.045,blue,16)
box("Spawn center",sp,(.16,.16,.02),cyan,pi/4)

# Metadata empties used as placeholders for future engine integration.
markers={"SPAWN_PLAYER":(-.25,-3.54,.08),"EXIT_ENTRY":(-.25,-4.95,.08),
         "EVENT_MAIN_CONSOLE":(-1.85,1.0,.08),"EVENT_ARCHIVE":(4.03,2.5,.08),
         "EVENT_ANALYZER":(2.57,-.96,.08),"EVENT_ENTRY_TERMINAL":(-3.7,-3.45,.08)}
for n,at in markers.items():
    e=bpy.data.objects.new(n,None); bpy.context.collection.objects.link(e)
    e.empty_display_type="ARROWS";e.empty_display_size=.3;e.location=at
    e["role"] = n
# Compose mesh export: static grouped by material for fewer draw calls.
by_mat={}
for o in static: by_mat.setdefault(o.data.materials[0].name,[]).append(o)
merged=[]
for k,group in by_mat.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in group:o.select_set(True)
    bpy.context.view_layer.objects.active=group[0]
    bpy.ops.object.join()
    o=bpy.context.object;o.name="Static_"+k.replace(" ","_");merged.append(o)
# Set final animation properties and save game asset export.
scene.frame_start=1;scene.frame_end=72;scene.render.fps=12
scene.frame_set(1)
bpy.ops.object.select_all(action='DESELECT')
for o in merged+animated+[bpy.data.objects[n] for n in markers]:o.select_set(True)
bpy.context.view_layer.objects.active=merged[0]
bpy.ops.export_scene.gltf(filepath=str(out/"laboratorio_01.glb"),export_format="GLB",use_selection=True,export_animations=True,export_extras=True)
# Mesh budget, gameplay event placeholder and documentation.
for o in merged+animated:o.data.calc_loop_triangles()
triangles=sum(len(o.data.loop_triangles) for o in merged+animated)
vertices=sum(len(o.data.vertices) for o in merged+animated)
info={"id":"future_lab_01","status":"concept_asset_not_integrated","units":"meters","axes":"Blender XY floor, Z up; GLB standard Y-up","playable_outline":outline,
      "markers":markers,"start_actor":"existing_engine_actor_reference_unresolved","animation_fps":12,"duration_frames":72,"mesh_triangles":triangles,"mesh_vertices":vertices,
      "localization":{"it":"Laboratorio temporale","es":"Laboratorio temporal","en":"Temporal laboratory"},
      "collision_note":"Gameplay collision still needs conversion to engine-native format; room footprint and trigger markers are included."}
(out/"laboratorio_01.json").write_text(json.dumps(info,indent=2,ensure_ascii=False),encoding="utf-8")

# Presentation render: original environment model, no game screenshot.
box("Presentation backdrop",(0,0,-.63),(200,200,.18),background,export=False)
world=bpy.data.worlds.new("Soft daylight")
scene.world=world;world.use_nodes=True
world.node_tree.nodes.get("Background").inputs["Color"].default_value=(.54,.68,.87,1)
world.node_tree.nodes.get("Background").inputs["Strength"].default_value=.33

def area(name,at,power,size,color,target):
    bpy.ops.object.light_add(type="AREA",location=at)
    o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape="DISK";o.data.size=size;o.data.color=color
    o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
area("Soft daylight",(0,-4,12),1800,9,(.8,.90,1),(0,0,0))
area("Cool fill",(-7,2,7),1250,7,(.55,.85,1),(0,0,1))
area("Warm rim",(7,7,8),1250,6,(1,.72,.81),(0,0,0))
bpy.ops.object.camera_add(location=(9.8,-13.8,17.7))
cam=bpy.context.object;cam.name="Gameplay preview camera";scene.camera=cam
cam.data.type="ORTHO";cam.data.ortho_scale=16.3
def look(at,target):
    cam.location=at;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()
look((9.6,-14.5,17.2),(0,.2,.45))
cam.data.ortho_scale=17.4
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=24
scene.cycles.use_denoising=False
scene.cycles.max_bounces=3
scene.cycles.diffuse_bounces=2
scene.cycles.glossy_bounces=1
scene.cycles.transmission_bounces=0
scene.view_settings.view_transform='Standard'
scene.view_settings.look='None'
scene.view_settings.exposure=-.22
scene.render.resolution_percentage=100
scene.render.resolution_x=1000;scene.render.resolution_y=760
scene.render.image_settings.file_format="PNG"
scene.render.film_transparent=False
scene.render.filepath=str(out/"anteprima_1.png")
scene.frame_set(12)
bpy.ops.wm.save_as_mainfile(filepath=str(out/"laboratorio_01.blend"))
bpy.ops.render.render(write_still=True)
look((7.7,-10.6,11.2),(0,.45,.6));cam.data.ortho_scale=12.4
scene.render.filepath=str(out/"anteprima_2.png")
scene.frame_set(30);bpy.ops.render.render(write_still=True)
# Pan across room for footage with real screen scanline movement and spinning analyzer.
for f,at,t,scale in [(1,(8.8,-14,16.6),(0,0,.3),15.6),
                      (36,(6.8,-12.5,13.0),(0,.48,.5),14.4),
                      (72,(3.5,-11.8,12.0),(0,.7,.5),13.6)]:
    look(at,t);cam.data.ortho_scale=scale
    cam.keyframe_insert(data_path="location",frame=f);cam.keyframe_insert(data_path="rotation_euler",frame=f)
    cam.data.keyframe_insert(data_path="ortho_scale",frame=f)
scene.render.resolution_x=600;scene.render.resolution_y=450
scene.cycles.samples=12
scene.frame_step=2
scene.render.image_settings.file_format="PNG";scene.render.filepath=str(out/"frames"/"frame_")
(out/"frames").mkdir(exist_ok=True)
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(out/"laboratorio_01.blend"))
bpy.ops.render.render(animation=True)
print("MAP_SUMMARY",info)
