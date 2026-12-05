import sys,io,math,struct
from pathlib import Path
a=sys.argv[sys.argv.index('--')+1:]
sys.path.insert(0,a[1])
from studio_legacy.formats import xpck,xmpr
files=xpck.open_file(a[0])
meshes=[]
for name,data in files.items():
    if name.endswith('.prm'):
        m=xmpr.open_xmpr(io.BytesIO(data))
        props=struct.unpack_from('<I',data,12)[0]
        kind=struct.unpack_from('<I',data,props+52)[0]
        assert kind == (2 if '_col.' in m['name'] else 1), 'Wrong geometry kind'
        center=struct.unpack_from('<3f',data,props+24)
        half=struct.unpack_from('<3f',data,props+36)
        positions=m['vertices']['positions']
        assert all(abs(v[k]-center[k]) <= half[k]+.01 for v in positions for k in range(3)), 'Stale culling bounds'
        assert positions and all(math.isfinite(x) for v in positions for x in v)
        if m['name'].endswith('_col.yuka1'):
            assert all(abs(v[1]-.25)<.01 for v in positions), 'Expected horizontal Y-up floor'
            assert max(abs(v[0]) for v in positions)>50, 'Engine scale missing'
        meshes.append((m['name'],len(m['triangles'])))
print('PARSED',len(meshes),'mesh records',sum(t for n,t in meshes),'triangles')
print('COLLISION',[(n,t) for n,t in meshes if 'col' in n or 'kabe' in n])
assert len(meshes)==39
assert len([n for n,t in meshes if 'col' in n or 'kabe' in n])==14
print('PASS')

from studio_legacy.formats import animation_manager as am
anim=am.AnimationManager(reader=io.BytesIO(files['000.imm2']))
assert anim.AnimationName=='mr01i01' and anim.FrameCount==120
assert len(anim.Tracks[0].Nodes)==7
print('PASS: native UV animation, seven display tracks')
