# -*- coding: utf-8 -*-
"""Comprueba que work/field.fs contiene exactamente las traducciones.

Uso:
    python herramientas/verify_work.py
"""
import sys, os, io, json, glob

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import ff8codec as C
from fslib import Archive
from packfield import FieldStore


def main():
    store = FieldStore()
    files = sorted(glob.glob(os.path.join(ROOT, 'traduccion', '*.json')))
    print('campos a verificar:', len(files))

    orig_fi = open(os.path.join(ROOT, 'ext', 'data', 'field.fi'), 'rb').read()
    orig_fl = open(os.path.join(ROOT, 'ext', 'data', 'field.fl'), 'rb').read()
    orig_fs = open(os.path.join(ROOT, 'ext', 'data', 'field.fs'), 'rb').read()
    ao = Archive(orig_fi, orig_fl, orig_fs)

    ok = True
    for p in files:
        f = os.path.basename(p)[:-5]
        name = f + '.fs'
        if name.lower() not in ao.by_name:
            print(f, 'FALTA en el archivo'); ok = False; continue
        old = ao.get(name)
        new = store.read_entry(name)
        if len(old) != len(new):
            print(f, 'TAMANO INTERNO CAMBIADO', len(old), len(new)); ok = False; continue
        a = Archive(ao.get(f + '.fi'), ao.get(f + '.fl'), old)
        key = (f + '_es.msd').lower()
        if key not in a.by_name:
            print(f, 'sin MSD es'); ok = False; continue
        usize, off, comp = a.entries[a.by_name[key]]
        diffs = [i for i in range(len(old)) if old[i] != new[i]]
        bad = [i for i in diffs if not (off <= i < off + usize)]
        if bad:
            print(f, 'CAMBIOS FUERA DEL MSD', len(bad)); ok = False
        tr = json.load(io.open(p, encoding='utf-8'))
        got = [C.dec_west(t) for t in C.msd_texts(new[off:off + usize])]
        if got != tr:
            print(f, 'TEXTO DISTINTO', sum(1 for x, y in zip(got, tr) if x != y))
            ok = False
        else:
            print('%-12s ok  %3d mensajes  %d bytes cambiados' % (f, len(tr), len(diffs)))
    store.close()
    print('TODO OK' if ok else 'HAY PROBLEMAS')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
