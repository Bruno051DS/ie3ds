#!/usr/bin/env python3
"""Build an experimental mr01i01 geometry replacement for a verified ie_b.fa.

This produces a Future Patch v1 archive containing only original replacement
bytes and references to unchanged ranges in the user's own base archive.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import tempfile
import zipfile
import os

BASE_SIZE = 310224596
BASE_SHA256 = 'dab550d34a8be876f0da79cb66fe8d60281f88330f28746da4f8adccf9616baf'
SLOT_OFFSET = 139073188
SLOT_SIZE = 698780
BLOCK = 65536


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda: f.read(1024*1024), b''):
            h.update(b)
    return h.hexdigest()


def build(base, model, output):
    base, model, output = map(Path, (base, model, output))
    if output.exists():
        raise FileExistsError(output)
    if base.stat().st_size != BASE_SIZE or digest(base) != BASE_SHA256:
        raise ValueError('This test requires the verified European Wildfire ie_b.fa revision.')
    replacement = model.read_bytes()
    if replacement[:4] != b'XPCK' or not len(replacement) <= SLOT_SIZE:
        raise ValueError('Replacement must be an XPCK model no larger than the original slot.')
    replacement += bytes(SLOT_SIZE-len(replacement))
    target_hash = hashlib.sha256()
    with base.open('rb') as f:
        remaining = SLOT_OFFSET
        while remaining:
            b = f.read(min(1024*1024, remaining))
            target_hash.update(b)
            remaining -= len(b)
        target_hash.update(replacement)
        f.seek(SLOT_OFFSET+SLOT_SIZE)
        for b in iter(lambda: f.read(1024*1024), b''):
            target_hash.update(b)
    manifest = {
        'format': 'future-delta-v1',
        'base_size': BASE_SIZE,
        'base_sha256': BASE_SHA256,
        'target_size': BASE_SIZE,
        'target_sha256': target_hash.hexdigest(),
        'test_slot': 'data/map/mr01i01/mr01i01.xc',
        'container_path': 'ie_b.fa',
        'title_id': '0004000000136C00',
        'status': 'experimental_geometry_swap_not_emulator_verified',
    }
    fd, temp = tempfile.mkstemp(dir=output.parent)
    os.close(fd)
    try:
        with zipfile.ZipFile(temp, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            with z.open('delta', 'w', force_zip64=True) as delta:
                def copy_range(start, length):
                    for p in range(start, start+length, BLOCK):
                        n = min(BLOCK, start+length-p)
                        delta.write(b'C'+struct.pack('<QI', p, n))
                copy_range(0, SLOT_OFFSET)
                for p in range(0, SLOT_SIZE, BLOCK):
                    b = replacement[p:p+BLOCK]
                    delta.write(b'D'+struct.pack('<I', len(b))+b)
                copy_range(SLOT_OFFSET+SLOT_SIZE, BASE_SIZE-SLOT_OFFSET-SLOT_SIZE)
                delta.write(b'E')
            z.writestr('manifest.json', json.dumps(manifest, indent=2))
        os.link(temp, output)
    finally:
        os.unlink(temp)
    return manifest


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('base', help='Original ie_b.fa from the user’s own game')
    p.add_argument('model', help='Original laboratory_01_go_static.xc asset')
    p.add_argument('output', help='New .futurepatch file')
    a = p.parse_args()
    print(json.dumps(build(a.base, a.model, a.output), indent=2))
