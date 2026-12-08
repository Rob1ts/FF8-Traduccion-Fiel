# -*- coding: utf-8 -*-
"""Muestra el japones, el espanol oficial y la traduccion de un campo.

Uso:
    python herramientas/dump_field.py bgroom_4
    python herramientas/dump_field.py bgroom_4 10 30
"""
import sys, os, io, json, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import ff8codec as C
from fslib import Archive


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('campo')
    ap.add_argument('desde', nargs='?', type=int, default=0)
    ap.add_argument('hasta', nargs='?', type=int, default=None)
    a = ap.parse_args()

    d = os.path.join(ROOT, 'ext', 'data')
    outer = Archive(open(os.path.join(d, 'field.fi'), 'rb').read(),
                    open(os.path.join(d, 'field.fl'), 'rb').read(),
                    open(os.path.join(d, 'field.fs'), 'rb').read())
    inner = Archive(outer.get(a.campo + '.fi'), outer.get(a.campo + '.fl'),
                    outer.get(a.campo + '.fs'))
    jp = [C.dec_jp(x) for x in C.msd_texts(inner.get(a.campo + '_jp.msd'))]
    es = [C.dec_west(x) for x in C.msd_texts(inner.get(a.campo + '_es.msd'))]
    tr = json.load(io.open(os.path.join(ROOT, 'traduccion', a.campo + '.json'),
                           encoding='utf-8'))

    hi = a.hasta if a.hasta is not None else max(len(jp), len(es), len(tr))
    print('%s: jp %d / es %d / tr %d' % (a.campo, len(jp), len(es), len(tr)))
    for i in range(max(0, a.desde), min(hi, max(len(jp), len(es), len(tr)))):
        j = jp[i] if i < len(jp) else '<sin JP>'
        e = es[i] if i < len(es) else '<sin ES>'
        t = tr[i] if i < len(tr) else '<sin TR>'
        print('--- [%d]%s' % (i, '' if e == t else '  (cambia)'))
        print('  JP:', j.replace('\n', '\\n'))
        print('  ES:', e.replace('\n', '\\n'))
        print('  TR:', t.replace('\n', '\\n'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
