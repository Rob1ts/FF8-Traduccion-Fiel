import struct, os, json, shutil

def read_index(fp):
    fp.seek(0)
    count = struct.unpack('<I', fp.read(4))[0]
    ents = []
    for _ in range(count):
        l = struct.unpack('<I', fp.read(4))[0]
        name = fp.read(l).decode('cp1252', 'replace')
        off, size = struct.unpack('<QI', fp.read(12))
        ents.append([name, off, size])
    return ents, fp.tell()

def write_index(fp, ents, index_len):
    fp.seek(0)
    buf = bytearray()
    buf += struct.pack('<I', len(ents))
    for name, off, size in ents:
        # los nombres se leyeron con 'replace' (cp1252): latin-1 conserva los
        # bytes originales aunque hubiera alguno no decodificable
        nb = name.encode('latin-1')
        buf += struct.pack('<I', len(nb)) + nb + struct.pack('<QI', off, size)
    if len(buf) != index_len:
        raise ValueError('indice reconstruido de %d bytes, se esperaban %d'
                         % (len(buf), index_len))
    fp.seek(0)
    fp.write(buf)

def patch(zzz, replacements, backup_dir='backup'):
    os.makedirs(backup_dir, exist_ok=True)
    with open(zzz, 'r+b') as fp:
        ents, index_len = read_index(fp)
        idx = {e[0].lower(): e for e in ents}
        fp.seek(0)
        orig_index = fp.read(index_len)
        with open(os.path.join(backup_dir, 'zzz_index.bin'), 'wb') as bf:
            bf.write(orig_index)
        log = {}
        for name, data in replacements.items():
            e = idx.get(name.lower())
            if e is None:
                raise KeyError(name)
            log[name] = {'old_off': e[1], 'old_size': e[2]}
            fp.seek(0, 2)
            off = fp.tell()
            fp.write(data)
            e[1], e[2] = off, len(data)
            log[name].update({'new_off': off, 'new_size': len(data)})
        write_index(fp, ents, index_len)
    with open(os.path.join(backup_dir, 'zzz_patch_log.json'), 'w') as lf:
        json.dump(log, lf, indent=1)
    return log

def restore(zzz, backup_dir='backup'):
    with open(zzz, 'r+b') as fp, open(os.path.join(backup_dir, 'zzz_index.bin'), 'rb') as bf:
        fp.seek(0)
        fp.write(bf.read())
