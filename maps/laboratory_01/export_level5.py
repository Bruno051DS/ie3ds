"""Native map export for the original Future lab using Studio Eleven 1.2.0.
Demo 0.3 is verified in Azahar; see VALIDATION.md.
"""
import bpy, bmesh, math, sys, json, struct
from pathlib import Path
from types import SimpleNamespace
from mathutils import Matrix

# Engine scale verified against Canon in Azahar.
ENGINE_SCALE = 10.0
ENGINE_BASIS = Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)))

args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0])
sys.path.insert(0,args[1])  # directory containing studio_legacy package
import studio_legacy
from studio_legacy.operators.fileio_xpck import fileio_write_xpck
from studio_legacy.templates import get_template_by_name
from studio_legacy.formats import xpck,xmpr
# Only exporter-required mesh property, avoiding UI add-on installation.
bpy.utils.register_class(studio_legacy.Level5MeshProperties)
bpy.types.Mesh.level5_properties=bpy.props.PointerProperty(type=studio_legacy.Level5MeshProperties)

s=bpy.context.scene
s.frame_set(1)
for o in list(s.objects):
    if o.type!='MESH' or o.name=='Presentation backdrop':
        bpy.data.objects.remove(o,do_unlink=True)
# Add the experimental collision geometry as separate meshes with expected suffixes.
bpy.ops.import_scene.gltf(filepath=str(out/'laboratorio_01_collision.glb'))
s.frame_set(1)
# Retain seven independent display ribbons for native UV animation.
scan_objects=[o for o in s.objects if o.type=='MESH' and 'animated sweep' in o.name]
for j,obj in enumerate(scan_objects):obj.name=f'mr01i01.scan{j}'
meshes=[];textures={};texprojs=[];scan_texprojs=[]
def srgb(v):return 12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055
for i,o in enumerate([o for o in s.objects if o.type=='MESH']):
    if o.name.startswith('future_lab_col'):
        o.name='mr01i01_col.yuka'+o.name.split('future_lab_col',1)[1]
    elif o.name.startswith('future_lab_kabe'):
        o.name='mr01i01_col.kabe'+o.name.split('future_lab_kabe',1)[1]
    elif not o.name.startswith('mr01i01.scan'):
        o.name=f'mr01i01.future_{i:02d}'
    # Bake a static mesh at first frame. World transforms must be applied for this exporter.
    o.animation_data_clear()
    m=Matrix.Scale(ENGINE_SCALE,4) @ ENGINE_BASIS @ o.matrix_world.copy()
    o.parent=None
    o.matrix_world=Matrix.Identity(4)
    o.data.transform(m)
    bm=bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    bm.to_mesh(o.data);bm.free();o.data.update()
    uv=o.data.uv_layers.active
    if not uv:uv=o.data.uv_layers.new(name='UVMap')
    for l in uv.data:l.uv=(.5,.5)
    colors=o.data.vertex_colors.active or o.data.vertex_colors.new(name='Color')
    for value in colors.data:value.color=(1,1,1,1)
    mat=o.data.materials[0] if len(o.data.materials) else None
    c=tuple(mat.diffuse_color) if mat else (.22,.22,.22,1)
    color=tuple(max(0,min(1,srgb(k))) for k in c[:3])+(1,)
    # One simple original flat-color texture for every material / mesh.
    material_name=f'flab_mat_{i:02d}'
    image_name=f'flab_tex_{i:02d}'
    im=bpy.data.images.new(image_name,width=8,height=8,alpha=True)
    if o.name.startswith('mr01i01.scan'):
        # An original color cycle, scrolled by the native XIMA track.
        palette=[(.04,.55,.72,1),(.1,.85,.85,1),(.65,1,1,1),(1,1,1,1),
                 (1,.45,.72,1),(.65,.2,.6,1),(.08,.38,.58,1),(.04,.55,.72,1)]
        im.pixels[:]=[v for y in range(8) for c in palette for v in c]
        scan_texprojs.append(f'flab_uv_{i:02d}')
    else:im.pixels[:]=color*64
    im.update()
    o.data.level5_properties.draw_priority=21
    meshes.append(SimpleNamespace(name=o.name,material_name=material_name))
    textures[image_name]={'format':'RGBA8','linked_material':[material_name]}
    texprojs.append([f'flab_uv_{i:02d}',material_name,0])
    print('EXPORT_MESH',o.name,len(o.data.polygons))
class Reporter:
    def report(self,k,m):print(k,m)
target=out/'laboratorio_01_go_static.xc'
res=fileio_write_xpck(Reporter(),bpy.context,str(target),[get_template_by_name('Inazuma Eleven'),'Map'],'MESH',
                      meshes=meshes,textures=textures,texprojs=texprojs)
assert target.exists() and target.read_bytes()[:4]==b'XPCK'
files=xpck.open_file(str(target))
# The legacy template's mode value is not a map identifier: this property
# distinguishes drawable map geometry (1) from invisible collision geometry (2).
for name, raw in list(files.items()):
    if not name.endswith('.prm'): continue
    data=bytearray(raw)
    props=struct.unpack_from('<I',data,12)[0]
    no,nlen=struct.unpack_from('<II',data,48)
    mesh_name=data[no:no+nlen].rstrip(b'\0').decode('shift_jis')
    is_collision='_col.' in mesh_name
    struct.pack_into('<II',data,props+48,0 if is_collision else 21,2 if is_collision else 1)
    # The legacy writer reads stale object dimensions after transform baking.
    # Set native bounds from the actual Y-up vertices for correct culling.
    import io
    decoded=xmpr.open_xmpr(io.BytesIO(raw))
    positions=decoded['vertices']['positions']
    low=[min(v[k] for v in positions) for k in range(3)]
    high=[max(v[k] for v in positions) for k in range(3)]
    struct.pack_into('<6f',data,props+24,*[(a+b)/2 for a,b in zip(low,high)],
                     *[(b-a)/2 for a,b in zip(low,high)])
    files[name]=bytes(data)
# Native map UV animation uses the map's own name and plays independently
# of the phase script, so the player remains under normal engine control.
import zlib
from studio_legacy.formats import animation_manager as am,minf,res
from studio_legacy.animation import UVMove
nodes=[]
for j,name in enumerate(scan_texprojs):
    nodes.append(am.Node(zlib.crc32(name.encode()),True,[
        am.Frame(0,UVMove(j/7,0)),am.Frame(120,UVMove(1+j/7,0))]))
anim=am.AnimationManager(Format='XIMA',Version='V2',AnimationName='mr01i01',
                         FrameCount=120,Tracks=[am.Track('UVMove',0,nodes)])
files['000.imm2']=anim.Save()
files['000.imminf']=minf.write_minf1('mr01i01','mr01i01',1,0,120)
items,strings=res.make_library(meshes=meshes,textures=textures,texprojs=texprojs,
    animations={'uv':{'name':'mr01i01','split_animation':{'split':[SimpleNamespace(name='mr01i01')]}}})
files['RES.bin']=res.write_res(bytes.fromhex('4348524330300000'),items,strings)
xpck.pack(files,str(target))
files=xpck.open_file(str(target))
print("XPCK_VALIDATION",len(files),[n for n in files if n.lower().endswith('.prm')])
assert len([n for n in files if n.lower().endswith('.prm')])==len(meshes)
assert 'RES.bin' in files
print('PCK_OK',target.stat().st_size)

print('ENGINE_AXES Y up; Blender meters scaled by',ENGINE_SCALE)
