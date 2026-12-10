# -*- coding: utf-8 -*-
"""Ensambla work/field.fi + work/field.fs dentro de main.zzz.

El parche es aditivo y reversible: los datos nuevos se anaden al final del
fichero y solo se reescriben las dos entradas del indice.

Uso:
    python herramientas/assemble.py                 # plan (no escribe)
    python herramientas/assemble.py --write         # aplica
    python herramientas/assemble.py --restore       # restaura el indice original
    python herramientas/assemble.py --game "D:\\...\\main.zzz"
"""
import sys, os, argparse, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zzzpatch

ENTRIES = ['data\\field.fi', 'data\\field.fs']


def read_entry(fp, name):
    ents, index_len = zzzpatch.read_index(fp)
    idx = {e[0].lower(): e for e in ents}
    e = idx.get(name.lower())
    if e is None:
        raise KeyError(name)
    fp.seek(e[1])
    return fp.read(e[2]), len(ents), index_len


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--game', default=os.environ.get('FF8_GAME'))
    ap.add_argument('--work', default='work')
    ap.add_argument('--backup', default='backup')
    ap.add_argument('--write', action='store_true')
    ap.add_argument('--restore', action='store_true')
    a = ap.parse_args()
    if not a.game or not os.path.exists(a.game):
        print('falta --game o FF8_GAME')
        return 1
    if a.restore:
        zzzpatch.restore(a.game, a.backup)
        print('indice restaurado desde %s' % a.backup)
        return 0

    new_data = {}
    for name in ENTRIES:
        p = os.path.join(a.work, name.split('\\')[-1])
        if not os.path.exists(p):
            print('falta', p)
            return 1
        with open(p, 'rb') as fp:
            new_data[name] = fp.read()

    with open(a.game, 'rb') as fp:
        for name in ENTRIES:
            old, count, index_len = read_entry(fp, name)
            new = new_data[name]
            print('%-16s actual %12d  nuevo %12d  delta %+d'
                  % (name, len(old), len(new), len(new) - len(old)))
        print('entradas en el indice: %d  (indice %d bytes)' % (count, index_len))
        total = sum(len(v) for v in new_data.values())
        free = shutil.disk_usage(os.path.dirname(a.game)).free
        print('bytes a anadir: %d (%.1f MB)   libre: %.1f GB'
              % (total, total / 1048576.0, free / 1073741824.0))
        if free < total + 200 * 1048576:
            print('AVISO: poco espacio libre')

    if not a.write:
        print('\n(dry-run; usa --write para aplicar)')
        return 0

    log = zzzpatch.patch(a.game, new_data, backup_dir=a.backup)
    print('\nparche aplicado:')
    for k, v in log.items():
        print('  %-16s %12d -> %12d @ %d' % (k, v['old_size'], v['new_size'], v['new_off']))

    with open(a.game, 'rb') as fp:
        ok = True
        for name in ENTRIES:
            got, count, index_len = read_entry(fp, name)
            same = got == new_data[name]
            print('verificacion %-16s %s (%d bytes)'
                  % (name, 'OK' if same else 'FALLO', len(got)))
            ok = ok and same
    print('ASSEMBLE OK' if ok else 'ASSEMBLE FALLO')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
