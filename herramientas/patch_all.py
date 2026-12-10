# -*- coding: utf-8 -*-
"""Aplica todas las traducciones de `traduccion/*.json` a `work/field.fs`.

Cada mensaje se escribe dentro del hueco del MSD español original y se
rellena con ceros; nunca se mueve ningun dato del archivo.

Uso (desde la raiz del repositorio):
    python herramientas/prepare.py --game "...\\main.zzz"   # 1. extraer
    python herramientas/patch_all.py                        # 2. comprobar
    python herramientas/patch_all.py --write                # 3. aplicar
"""
import sys, os, io, json, glob, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import ff8codec as C
from packfield import FieldStore, patch_field


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--trans', default=os.path.join(ROOT, 'traduccion'))
    a = ap.parse_args()

    store = FieldStore()
    files = sorted(glob.glob(os.path.join(a.trans, '*.json')))
    print('campos en %s: %d' % (a.trans, len(files)))
    pending = []
    for p in files:
        f = os.path.basename(p)[:-5]
        with io.open(p, encoding='utf-8') as fp:
            tr = json.load(fp)
        inner = store.open_inner(f)
        key = (f + '_es.msd').lower()
        cur = [C.dec_west(x) for x in C.msd_texts(inner.get(key))]
        if cur == tr:
            continue
        raw = inner.get(key)
        new = C.msd_build([C.enc_west(s) for s in tr])
        pending.append((f, len(new), len(raw), new))

    over = [x for x in pending if x[1] > x[2]]
    print('pendientes: %d   no caben: %d' % (len(pending), len(over)))
    for f, n, cap, _ in over:
        print('  NO CABE %-12s %d > %d (+%d)' % (f, n, cap, n - cap))
    if over:
        store.close()
        return 1
    if a.write:
        done = 0
        try:
            for f, n, cap, new in pending:
                patch_field(store, f, 'es', new)
                done += 1
        except Exception:
            # el indice en memoria ya apunta a las entradas escritas: guardarlo
            # en close() deja field.fi y field.fs coherentes aunque falle algo
            store.close()
            raise
        store.close()
        print('aplicados: %d' % done)
    else:
        store.close()
        print('(simulacion; usa --write para aplicar)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
