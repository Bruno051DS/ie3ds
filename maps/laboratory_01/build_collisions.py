"""Build independent collision geometry for the original lab map."""
import bpy, sys, math, json
from pathlib import Path
p=Path(sys.argv[sys.argv.index('--')+1])
info=json.loads((p/'laboratorio_01.json').read_text())
outline=[tuple(v) for v in info['playable_outline']]
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mesh(name, v,f):
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update()
    o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);return o
# Fit collider inside the visual shell. Keep the southern entry open.
poly=[(x*.959,y*.959) for x,y in outline];z=.025
floor=mesh('future_lab_col1',[(0,0,z)]+[(x,y,z) for x,y in poly],
           [(0,i+1,(i+1)%len(poly)+1) for i in range(len(poly))])
entry=mesh('future_lab_col2',[(-1.15,-5.33,z),(.61,-5.33,z),(.61,-4.65,z),(-1.15,-4.65,z)],[(0,1,2),(0,2,3)])
edges=[]
for i,(a,b) in enumerate(zip(poly,poly[1:]+poly[:1])):
    if i==1:
        edges.append((a,(-1.15,a[1])));edges.append(((.61,b[1]),b))
    else: edges.append((a,b))
def vertical_edges(name,segments,h):
    v=[];f=[]
    for a,b in segments:
        start=len(v)
        v.extend([(a[0],a[1],z),(b[0],b[1],z),(b[0],b[1],h),(a[0],a[1],h)])
        f.extend([(start,start+1,start+2),(start,start+2,start+3)])
    return mesh(name,v,f)
vertical_edges('future_lab_kabe1',edges,2.7)
def rect(cx,cy,w,d,rot=0):
    return [(cx+x*math.cos(rot)-y*math.sin(rot),cy+x*math.sin(rot)+y*math.cos(rot)) for x,y in [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]]
def circle(cx,cy,r,n=12):
    return [(cx+r*math.cos(i*2*math.pi/n),cy+r*math.sin(i*2*math.pi/n)) for i in range(n)]
obstacles=[
 ('command_island',rect(-1.85,2.45,4.0,1.28),1.83),
 ('server_bank',rect(-5.22,-.22,.75,4.25),1.84),
 ('analyzer',circle(2.57,.52,1.37),.90),
 ('east_kiosk',rect(4.70,2.50,.94,.84,-math.pi/2),1.7),
 ('entry_kiosk',rect(-4.,-2.65,.94,.84,math.pi/7),1.7),
]
for i,x in enumerate((-3.16,-1.85,-.54)):obstacles.append((f'chair_{i+1}',rect(x,1.4,.64,.64),1.1))
for i,(x,y) in enumerate(((-4.48,3.33),(4.82,-2.50),(4.25,3.70))):obstacles.append((f'plant_{i+1}',circle(x,y,.64,8),1.34))
for i,(name,pl,h) in enumerate(obstacles,2):
    o=vertical_edges(f'future_lab_kabe{i}',list(zip(pl,pl[1:]+pl[:1])),h)
    o['tag']=name
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=str(p/'laboratorio_01_collision.glb'),export_format='GLB',use_selection=True,export_extras=True)
info['collision_mesh']='laboratorio_01_collision.glb'
info['obstacles']=[{'id':n,'footprint':pl,'height':h} for n,pl,h in obstacles]
info['collision_note']='Independent triangulated floor and wall/obstacle collider mesh prepared; native game conversion and in-engine testing still required.'
(p/'laboratorio_01.json').write_text(json.dumps(info,indent=2,ensure_ascii=False),encoding='utf-8')
print('Collision exported:',len(bpy.data.objects),'meshes')
