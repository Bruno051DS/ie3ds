import sys,io
from pathlib import Path
a=sys.argv[sys.argv.index('--')+1:]
sys.path.insert(0,a[1])
from studio_legacy.formats import xpck,xmpr
files=xpck.open_file(a[0])
meshes=[]
for name,data in files.items():
    if name.endswith('.prm'):
        m=xmpr.open_xmpr(io.BytesIO(data))
        meshes.append((m['name'],len(m['triangles'])))
print('PARSED',len(meshes),'mesh records',sum(t for n,t in meshes),'triangles')
print('COLLISION',[(n,t) for n,t in meshes if 'col' in n or 'kabe' in n])
assert len(meshes)==39
assert len([n for n,t in meshes if 'col' in n or 'kabe' in n])==14
print('PASS')
