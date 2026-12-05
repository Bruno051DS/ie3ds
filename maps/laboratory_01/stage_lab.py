#!/usr/bin/env python3
"""Stage the laboratory demo from a verified local Wildfire ie_b.fa.

No original game bytes are included with the project. Slots and metadata edits
apply only to the base revision verified below.
"""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import struct
import tempfile

BASE_SIZE=310224596
BASE_SHA256='dab550d34a8be876f0da79cb66fe8d60281f88330f28746da4f8adccf9616baf'
SLOTS={
    'laboratorio_01_go_static.xc':(139073188,698780),
    'source/lab_npcs.bin':(139064808,3952),
    'source/lab_minimap.xi':(139771972,19068),
    'source/phase_set_c01_0.03.xq.txt.xq':(309988700,2768),
    'source/c01_trigger_0.01.xq.txt.xq':(309943040,4420),
}


def stage(base,output):
    base,output=Path(base),Path(output)
    if output.exists():raise FileExistsError(output)
    h=hashlib.sha256()
    with base.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    if base.stat().st_size!=BASE_SIZE or h.hexdigest()!=BASE_SHA256:
        raise ValueError('Wrong Wildfire base revision (SHA-256 mismatch)')
    assets=Path(__file__).resolve().parent
    fd,temp=tempfile.mkstemp(dir=output.parent);os.close(fd)
    try:
        shutil.copyfile(base,temp)
        with open(temp,'r+b') as f:
            def replace(offset,capacity,payload):
                if len(payload)>capacity:raise ValueError('Replacement exceeds its reserved slot')
                f.seek(offset);f.write(payload);f.write(bytes(capacity-len(payload)))
            for name,(offset,capacity) in SLOTS.items():
                replace(offset,capacity,(assets/name).read_bytes())
            # The room uses both map-local and base NPC tables.
            replace(303393784,2192,(assets/'source/lab_npcs.bin').read_bytes())
            # The phase metadata must agree with the new-game XQ map load.
            f.seek(306296752);cfg=f.read(2448)
            if cfg.count(b'mr21b01\0')!=1:raise ValueError('Unexpected phase metadata')
            replace(306296752,2448,cfg.replace(b'mr21b01\0',b'mr01i01\0'))
            # Native minimap extents; X horizontal and Z vertical.
            for offset,value in zip((68,80,92,104),(-65.,-55.,65.,55.)):
                f.seek(139794360+offset);f.write(struct.pack('<f',value))
        os.link(temp,output)
    finally:os.unlink(temp)
    return output


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base');p.add_argument('output');a=p.parse_args()
    print(stage(a.base,a.output))
