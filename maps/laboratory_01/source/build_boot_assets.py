"""Build original empty NPC config and a schematic minimap for the test room.

Usage: python build_boot_assets.py OUT_DIR LEGACY_ADDON_PARENT
"""
from pathlib import Path
import struct,sys,zlib,types
from PIL import Image,ImageDraw


def align(data,n=16,fill=255):
    return data+bytes([fill])*((-len(data))%n)


def empty_config(tags):
    records=[]
    for tag in tags:
        records += [(tag+'_BEGIN',[0]),(tag+'_END',[])]
    keys=list(dict.fromkeys(n for n,v in records))
    entries=b''
    for name,args in records:
        types_tag=b'\x01' if args else b''
        entry=struct.pack('<IB',zlib.crc32(name.encode()),len(args))+types_tag
        entry=align(entry,4)
        entry+=b''.join(struct.pack('<i',v) for v in args)
        entries+=entry
    entries=align(bytes(16)+entries)
    keydata=b'';ks=b''
    for name in keys:
        keydata+=struct.pack('<II',zlib.crc32(name.encode()),len(ks))
        ks+=name.encode()+b'\0'
    keydata=align(bytes(16)+keydata)
    start=len(keydata)
    keydata=align(keydata+ks)
    keydata=struct.pack('<4I',len(keydata),len(keys),start,len(ks))+keydata[16:]
    result=entries+keydata+bytes.fromhex('01743262fe01000001')
    result=align(result)
    return struct.pack('<4I',len(records),len(entries),0,0)+result[16:]


def minimap():
    size=256
    im=Image.new('RGBA',(size,size),(0,0,0,0));d=ImageDraw.Draw(im)
    def p(x,y):return ((x+6.5)/13*size,(5.5-y)/11*size)
    def polygon(points,fill,outline=None,width=1):
        d.polygon([p(x,y) for x,y in points],fill=fill)
        if outline:d.line([p(x,y) for x,y in points+[points[0]]],fill=outline,width=width)
    def rect(cx,cy,w,h,fill):
        polygon([(cx-w/2,cy-h/2),(cx+w/2,cy-h/2),(cx+w/2,cy+h/2),(cx-w/2,cy+h/2)],fill)
    shape=[(-5.9,-3.6),(-4.45,-5.05),(4.1,-5.05),(6,-3.25),(6,3.3),(4.55,4.8),(-4.4,4.8),(-5.9,3.25)]
    polygon(shape,(137,199,221,255),(232,246,255,255),5)
    rect(-1.85,2.45,3.95,1.22,(31,70,95,255))
    rect(-5.22,.0,.68,4.3,(44,90,116,255))
    for x in (-3.16,-1.85,-.54):rect(x,2.65,.85,.22,(79,246,245,255))
    rect(-4,-2.65,.8,.8,(44,90,116,255))
    rect(4.7,2.5,.9,.8,(44,90,116,255))
    x1,y1=p(2.57-1.3,.52+1.3);x2,y2=p(2.57+1.3,.52-1.3)
    d.ellipse((x1,y1,x2,y2),fill=(34,77,102,255),outline=(93,245,241,255),width=4)
    for x,y in [(-4.48,3.33),(4.82,-2.5),(4.25,3.7)]:
        px,py=p(x,y);d.ellipse((px-6,py-6,px+6,py+6),fill=(42,146,126,255))
    return im


if __name__=='__main__':
    output=Path(sys.argv[1]);output.mkdir(parents=True,exist_ok=True)
    (output/'lab_npcs.bin').write_bytes(empty_config(('NPC_BASE','NPC_PRESET','NPC_APPEAR')))
    im=minimap();im.save(output/'lab_minimap.png')
    # Studio Eleven is an external MIT dependency, not copied into the project.
    legacy=Path(sys.argv[2])/'studio_legacy'
    for sub in ('','utils','formats'):
        n='studio_legacy'+('.'+sub if sub else '')
        module=types.ModuleType(n);module.__path__=[str(legacy/sub)];sys.modules[n]=module
    import studio_legacy.utils as utils
    from studio_legacy.utils import img_tool,img_format
    for n in dir(img_tool):
        if not n.startswith('_'):setattr(utils,n,getattr(img_tool,n))
    from studio_legacy.formats import imgc
    # The exporter expects Blender-style bottom-up float RGBA pixels.
    pixels=[]
    for y in range(im.height-1,-1,-1):
        for x in range(im.width):pixels.extend(v/255 for v in im.getpixel((x,y)))
    image=types.SimpleNamespace(size=im.size,pixels=pixels)
    encoded=imgc.write(image,img_format.RGBA8())
    (output/'lab_minimap.xi').write_bytes(encoded)
    print('MAP_BYTES',len(encoded),'NPC_BYTES',len(empty_config(('NPC_BASE','NPC_PRESET','NPC_APPEAR'))))
