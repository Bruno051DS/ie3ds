"""Read an existing root RomFS file from an unencrypted NCSD/NCCH container.

Read-only: does not modify the source game, rebuild its hashes, or decrypt it.
"""
from pathlib import Path
import struct


def _read(f, offset, count, limit):
    if offset < 0 or count < 0 or offset + count > limit:
        raise ValueError('Container offset is outside the source file.')
    f.seek(offset)
    data = f.read(count)
    if len(data) != count:
        raise ValueError('Container file is truncated.')
    return data


def locate_root_file(path, name, expected_title=None):
    """Return (absolute_offset, size, title_id) for a root RomFS file."""
    if not name or '/' in name or '\\' in name:
        raise ValueError('Only root RomFS filenames are supported.')
    path = Path(path)
    limit = path.stat().st_size
    with path.open('rb') as f:
        header = _read(f, 0, 512, limit)
        if header[256:260] == b'NCSD':
            units, size = struct.unpack_from('<II', header, 0x120)
            ncch = units * 512
            if not size or ncch + size * 512 > limit:
                raise ValueError('Invalid or truncated main NCSD partition.')
            header = _read(f, ncch, 512, limit)
        elif header[256:260] == b'NCCH':
            ncch = 0
        else:
            raise ValueError('Select an NCSD/NCCH game container (.cci/.3ds), not a 7z volume.')
        if header[256:260] != b'NCCH':
            raise ValueError('Main partition is not NCCH.')
        if not header[0x18f] & 4:
            raise ValueError('This tool reads only an already unencrypted game container.')
        title = f'{struct.unpack_from("<Q", header, 0x118)[0]:016X}'
        if expected_title and title.upper() != expected_title.upper():
            raise ValueError('Wrong title ID for this patch.')
        shift = 9 + header[0x18e]
        if not 9 <= shift <= 15:
            raise ValueError('Invalid NCCH media unit size.')
        rom_units, rom_size = struct.unpack_from('<II', header, 0x1b0)
        rom = ncch + (rom_units << shift)
        rom_end = rom + (rom_size << shift)
        if not rom_size or rom_end > limit:
            raise ValueError('Invalid RomFS bounds.')
        ivfc = _read(f, rom, 0x60, rom_end)
        if ivfc[:4] != b'IVFC':
            raise ValueError('Expected an IVFC RomFS.')
        master_size = struct.unpack_from('<I', ivfc, 8)[0]
        # NCCH RomFS places the Level-3 directory/file layer after the master hashes.
        exponent = struct.unpack_from('<I', ivfc, 0x4c)[0]
        if not 9 <= exponent <= 20:
            raise ValueError('Invalid RomFS block size.')
        alignment = 1 << exponent
        level3 = rom + ((0x60 + master_size + alignment - 1) & ~(alignment - 1))
        h = struct.unpack('<10I', _read(f, level3, 40, rom_end))
        if h[0] != 40:
            raise ValueError('Unsupported RomFS Level-3 header.')
        file_offset, file_size, data_offset = h[7], h[8], h[9]
        if file_size > 64*1024*1024:
            raise ValueError('RomFS file table is unreasonably large.')
        table = _read(f, level3+file_offset, file_size, rom_end)
        offset = 0
        while offset < len(table):
            if offset+32 > len(table):
                raise ValueError('Truncated RomFS file entry.')
            parent, sibling, pos, size, hashnext, count = struct.unpack_from('<IIQQII', table, offset)
            end = offset+32+count
            if end > len(table) or count % 2:
                raise ValueError('Invalid RomFS filename.')
            filename = table[offset+32:end].decode('utf-16le')
            if parent == 0 and filename == name:
                start = level3+data_offset+pos
                if start+size > rom_end:
                    raise ValueError('RomFS file exceeds its partition.')
                return start, size, title
            offset = (end+3) & ~3
    raise ValueError(f'RomFS root file not found: {name}')


def extract_root_file(source, name, destination, expected_title=None):
    start, size, title = locate_root_file(source, name, expected_title)
    with Path(source).open('rb') as f, Path(destination).open('xb') as out:
        f.seek(start)
        remaining = size
        while remaining:
            data = f.read(min(1024*1024, remaining))
            if not data:
                raise ValueError('Game file became truncated while reading.')
            out.write(data)
            remaining -= len(data)
    return title
