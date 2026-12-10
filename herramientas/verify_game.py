# -*- coding: utf-8 -*-
"""Verifica el main.zzz ya parcheado contra `traduccion/*.json`.

Uso:
    python herramientas/verify_game.py --game "...\\main.zzz"
    set FF8_GAME=...   &   python herramientas/verify_game.py
"""
import sys, os, io, json, glob, struct, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import ff8codec as C
import zzzpatch
from fslib import Archive, lz4_block_decompress


class GameStore:
    def __init__(self, path):
        self.fp = open(path, 'rb')
        ents, il = zzzpatch.read_index(self.fp)
        self.zzz = {e[0].lower(): e for e in ents}
        self.fi = self.zzz_entry('data\\field.fi')
        self.fsn = io.BytesIO(self.zzz_entry('data\\field.fs'))
        flb = self.zzz_entry('data\\field.fl')
        names = [n for n in flb.decode('cp1252').split('\r\n') if n]
        self.index = {os.path.basename(n.replace('\\', '/')).lower(): i
                      for i, n in enumerate(names)}

    def zzz_entry(self, name):
        e = self.zzz[name.lower()]
        self.fp.seek(e[1])
        return self.fp.read(e[2])

    def rec(self, i):
        return struct.unpack_from('<III', self.fi, i * 12)

    def get(self, name):
        usize, off, comp = self.rec(self.index[name.lower()])
        self.fsn.seek(off)
        blob = self.fsn.read(usize)
        if comp == 0:
            return blob
        sec = struct.unpack_from('<I', blob, 0)[0]
        u2 = struct.unpack_from('<I', blob, 8)[0]
        return lz4_block_decompress(blob[12:sec], u2)

    def open_inner(self, field):
        return Archive(self.get(field + '.fi'), self.get(field + '.fl'),
                       self.get(field + '.fs'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--game', default=os.environ.get('FF8_GAME'))
    ap.add_argument('--trans', default=os.path.join(ROOT, 'traduccion'))
    a = ap.parse_args()
    if not a.game or not os.path.exists(a.game):
        print('falta --game o FF8_GAME')
        return 1

    st = GameStore(a.game)
    print('entradas field.fi:', len(st.index))
    ok = bad = 0
    fails = []
    for p in sorted(glob.glob(os.path.join(a.trans, '*.json'))):
        f = os.path.basename(p)[:-5]
        with io.open(p, encoding='utf-8') as fp:
            tr = json.load(fp)
        try:
            inner = st.open_inner(f)
            cur = [C.dec_west(x) for x in C.msd_texts(inner.get(f + '_es.msd'))]
        except Exception as e:
            fails.append((f, repr(e))); bad += 1; continue
        if cur == tr:
            ok += 1
        else:
            bad += 1
            n = sum(1 for x, y in zip(cur, tr) if x != y)
            fails.append((f, '%d mensajes difieren (len %d/%d)' % (n, len(cur), len(tr))))
    print('OK:', ok, ' MAL:', bad)
    for f, why in fails[:20]:
        print('  ', f, why)
    print('VERIFY GAME OK' if bad == 0 else 'VERIFY GAME FALLO')
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
