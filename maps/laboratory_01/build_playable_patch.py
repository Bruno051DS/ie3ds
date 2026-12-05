#!/usr/bin/env python3
"""Build a compact byte-delta from the verified base and locally staged demo.

Unchanged bytes are always COPY references; only changed bytes go into the
package. Original game archives must remain local.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import tempfile
import zipfile

BASE_SIZE=310224596
BASE_SHA256='dab550d34a8be876f0da79cb66fe8d60281f88330f28746da4f8adccf9616baf'
BLOCK=65536


def build(base,target,output):
    base,target,output=map(Path,(base,target,output))
    if output.exists():raise FileExistsError(output)
    if base.stat().st_size!=BASE_SIZE or target.stat().st_size!=BASE_SIZE:
        raise ValueError('Expected European Wildfire archive size')
    fd,temp=tempfile.mkstemp(dir=output.parent);os.close(fd)
    bh=hashlib.sha256();th=hashlib.sha256();offset=0;changed=0
    try:
        with zipfile.ZipFile(temp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
            with z.open('delta','w',force_zip64=True) as delta,base.open('rb') as src,target.open('rb') as dst:
                while b:=src.read(BLOCK):
                    t=dst.read(len(b));bh.update(b);th.update(t)
                    if b==t:delta.write(b'C'+struct.pack('<QI',offset,len(b)))
                    else:
                        p=0
                        while p<len(b):
                            same=b[p]==t[p];end=p+1
                            while end<len(b) and (b[end]==t[end])==same:end+=1
                            if same:delta.write(b'C'+struct.pack('<QI',offset+p,end-p))
                            else:
                                delta.write(b'D'+struct.pack('<I',end-p)+t[p:end]);changed+=end-p
                            p=end
                    offset+=len(b)
                delta.write(b'E')
            if bh.hexdigest()!=BASE_SHA256:raise ValueError('Wrong base revision (SHA-256 mismatch)')
            manifest=dict(format='future-delta-v1',base_size=BASE_SIZE,base_sha256=BASE_SHA256,
                target_size=BASE_SIZE,target_sha256=th.hexdigest(),container_path='ie_b.fa',
                title_id='0004000000136C00',demo='Future Laboratory 01',version='0.3',
                start='New game: Canon in laboratory; existing saves unsupported',
                changed_bytes=changed)
            z.writestr('manifest.json',json.dumps(manifest,indent=2))
        os.link(temp,output)
    finally:os.unlink(temp)
    return manifest


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base');p.add_argument('target');p.add_argument('output')
    a=p.parse_args();print(json.dumps(build(a.base,a.target,a.output),indent=2))
