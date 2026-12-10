import sys, os, struct, json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from fslib import Archive, lz4_block_decompress, lzss_decompress
from lz4pack import pack_lz4_entry

FIELD_DIR = os.path.join(ROOT, 'ext', 'data')
WORK = os.path.join(ROOT, 'work')
os.makedirs(WORK, exist_ok=True)


class FieldStore:
    """Maintains a growing field.fs; patches single entries in place (no offset shifts)."""

    def __init__(self):
        src_fi = os.path.join(FIELD_DIR, 'field.fi')
        work_fi = os.path.join(WORK, 'field.fi')
        if os.path.exists(work_fi):
            with open(work_fi, 'rb') as f:
                self.fi = bytearray(f.read())
        else:
            with open(src_fi, 'rb') as f:
                self.fi = bytearray(f.read())
        with open(os.path.join(FIELD_DIR, 'field.fl'), 'rb') as f:
            self.fl = f.read()
        self.names = [n for n in self.fl.decode('cp1252').split('\r\n') if n]
        self.index = {os.path.basename(n.replace('\\', '/')).lower(): i for i, n in enumerate(self.names)}
        src = os.path.join(FIELD_DIR, 'field.fs')
        dst = os.path.join(WORK, 'field.fs')
        if not os.path.exists(dst) or os.path.getsize(dst) < os.path.getsize(src):
            import shutil
            shutil.copyfile(src, dst)
        self.fp = open(dst, 'r+b')
        self.fp.seek(0, 2)
        self.end = self.fp.tell()

    def rec(self, i):
        return struct.unpack_from('<III', self.fi, i * 12)

    def set_rec(self, i, usize, off, comp):
        struct.pack_into('<III', self.fi, i * 12, usize, off, comp)

    def read_entry(self, name):
        i = self.index[name.lower()]
        usize, off, comp = self.rec(i)
        self.fp.seek(off)
        blob = self.fp.read(usize)
        if comp == 0:
            return blob
        if comp == 1:
            csize = struct.unpack_from('<I', blob, 0)[0]
            return lzss_decompress(blob[4:4 + csize], out_size=usize)
        if comp == 2:
            sec = struct.unpack_from('<I', blob, 0)[0]
            u2 = struct.unpack_from('<I', blob, 8)[0]
            return lz4_block_decompress(blob[12:sec], u2)
        raise ValueError('comp %d' % comp)

    def write_entry(self, name, data):
        i = self.index[name.lower()]
        blob = pack_lz4_entry(data)
        off = self.end
        self.fp.seek(off)
        self.fp.write(blob)
        self.end += len(blob)
        self.set_rec(i, len(data), off, 2)
        return off, len(blob)

    def open_inner(self, field):
        fi = self.read_entry(field + '.fi')
        fl = self.read_entry(field + '.fl')
        fs = self.read_entry(field + '.fs')
        return Archive(fi, fl, fs)

    def close(self):
        self.fp.close()
        with open(os.path.join(WORK, 'field.fi'), 'wb') as f:
            f.write(self.fi)
        # field.fl unchanged


def patch_field(store, field, lang, new_msd):
    a = store.open_inner(field)
    want = (field + '_' + lang + '.msd').lower()
    idx = a.by_name.get(want)
    if idx is None:
        raise KeyError(want)
    usize, off, comp = a.entries[idx]
    fs = bytearray(a.fs)
    if comp != 0:
        raise ValueError('inner comp %d' % comp)
    if len(new_msd) > usize:
        raise ValueError('%s %s too long: %d > %d' % (field, lang, len(new_msd), usize))
    fs[off:off + usize] = new_msd + b'\x00' * (usize - len(new_msd))
    newfs = bytes(fs)
    if len(newfs) != len(a.fs):
        raise ValueError('%s: tamano interno cambiado %d != %d' % (field, len(newfs), len(a.fs)))
    store.write_entry(field + '.fs', newfs)
    return usize, len(new_msd)
