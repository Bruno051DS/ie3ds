import json
from pathlib import Path
import struct
import tempfile
import unittest
import zipfile

from romfs_source import extract_root_file, locate_root_file
from future_patch import apply_source, create

TITLE = '0004000000136C00'


def container(path, payload):
    data = bytearray(128*1024)
    data[0x100:0x104] = b'NCSD'
    struct.pack_into('<II', data, 0x120, 32, len(data)//512-32)
    ncch = 0x4000
    data[ncch+0x100:ncch+0x104] = b'NCCH'
    struct.pack_into('<Q', data, ncch+0x118, int(TITLE,16))
    data[ncch+0x18f] = 4
    struct.pack_into('<II', data, ncch+0x1b0, 16, (len(data)-ncch-0x2000)//512)
    rom = ncch+0x2000
    data[rom:rom+4] = b'IVFC'
    struct.pack_into('<I', data, rom+8, 32)
    struct.pack_into('<I', data, rom+0x4c, 12)
    layer = rom+4096
    name = 'ie_b.fa'.encode('utf-16le')
    struct.pack_into('<10I', data, layer, 40,40,0,40,0,40,0,64,48,128)
    struct.pack_into('<IIQQII', data, layer+64, 0,0xffffffff,0,len(payload),0xffffffff,len(name))
    data[layer+96:layer+96+len(name)] = name
    data[layer+128:layer+128+len(payload)] = payload
    path.write_bytes(data)
    return data, layer+128


class RomFSReadTests(unittest.TestCase):
    def test_extract_from_ncsd_and_wrong_title(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            game = root/'source.cci'
            payload = bytes(range(256))*8
            before, start = container(game,payload)
            self.assertEqual(locate_root_file(game,'ie_b.fa',TITLE),(start,len(payload),TITLE))
            dest = root/'ie_b.fa'
            extract_root_file(game,'ie_b.fa',dest,TITLE)
            self.assertEqual(dest.read_bytes(),payload)
            self.assertEqual(game.read_bytes(),before)
            with self.assertRaises(ValueError):
                locate_root_file(game,'ie_b.fa','0000000000000000')
            with self.assertRaises(FileExistsError):
                extract_root_file(game,'ie_b.fa',dest,TITLE)

    def test_reject_encrypted_and_truncated_containers(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'source.cci'
            data, _ = container(p,b'test payload')
            data[0x4000+0x18f] = 0
            p.write_bytes(data)
            with self.assertRaises(ValueError):
                locate_root_file(p,'ie_b.fa')
            p.write_bytes(data[:8192])
            with self.assertRaises(ValueError):
                locate_root_file(p,'ie_b.fa')

    def test_apply_patch_directly_from_game(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base, modified, patch, game, result = [root/n for n in ('base.fa','modified.fa','update.futurepatch','source.cci','result.fa')]
            payload = bytes(range(256))*8
            base.write_bytes(payload)
            modified.write_bytes(payload[:500]+b'FUTURE'+payload[506:])
            create(base,modified,patch)
            with zipfile.ZipFile(patch) as z:
                entries = {n:z.read(n) for n in z.namelist()}
            manifest = json.loads(entries['manifest.json'])
            manifest.update(container_path='ie_b.fa',title_id=TITLE)
            entries['manifest.json'] = json.dumps(manifest).encode()
            with zipfile.ZipFile(patch,'w') as z:
                for name,data in entries.items():z.writestr(name,data)
            before, _ = container(game,payload)
            apply_source(game,patch,result)
            self.assertEqual(result.read_bytes(),modified.read_bytes())
            self.assertEqual(game.read_bytes(),before)
            with self.assertRaises(FileExistsError):
                apply_source(game,patch,result)
            container(game,b'X'*len(payload))
            with self.assertRaises(ValueError):
                apply_source(game,patch,root/'wrong.fa')
            self.assertFalse((root/'wrong.fa').exists())


if __name__ == '__main__':
    unittest.main()
