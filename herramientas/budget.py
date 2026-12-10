# -*- coding: utf-8 -*-
"""Presupuesto de espacio de cada campo (bytes libres en el MSD original).

Uso:
    python herramientas/budget.py            # resumen
    python herramientas/budget.py bgroom_4   # detalle de un campo
"""
import sys, os, io, json, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import ff8codec as C
from packfield import FieldStore


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('campo', nargs='?')
    ap.add_argument('--trans', default=os.path.join(ROOT, 'traduccion'))
    a = ap.parse_args()

    store = FieldStore()
    names = [a.campo] if a.campo else sorted(
        os.path.basename(p)[:-5] for p in
        __import__('glob').glob(os.path.join(a.trans, '*.json')))
    rows = []
    missing = []
    for f in names:
        with io.open(os.path.join(a.trans, f + '.json'), encoding='utf-8') as fp:
            tr = json.load(fp)
        inner = store.open_inner(f)
        key = f + '_es.msd'
        if key.lower() not in inner.by_name:
            missing.append(f)
            continue
        raw = inner.get(key)
        new = C.msd_build([C.enc_west(s) for s in tr])
        rows.append((f, len(raw), len(new), len(raw) - len(new)))
    store.close()

    for f in missing:
        print('  SIN MSD es %-14s (no esta en %s.fs)' % (f, f))
    if not rows:
        return 1 if missing else 0

    if a.campo:
        f, cap, new, free = rows[0]
        print('%-14s MSD original %d  traduccion %d  libre %+d' % (f, cap, new, free))
        return 0 if free >= 0 else 1

    over = [r for r in rows if r[3] < 0]
    tight = sorted(rows, key=lambda r: r[3])[:10]
    print('campos: %d   sin sitio: %d   sin MSD: %d' % (len(rows), len(over), len(missing)))
    print('mas justos:')
    for f, cap, new, free in tight:
        print('  %-14s libre %+d  (%d/%d)' % (f, free, new, cap))
    for f, cap, new, free in over:
        print('  NO CABE %-14s libre %+d' % (f, free))
    return 0 if not over and not missing else 1


if __name__ == '__main__':
    sys.exit(main())
