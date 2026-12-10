# -*- coding: utf-8 -*-
"""Extrae `data\\field.fi`, `data\\field.fl` y `data\\field.fs` de main.zzz a ext/data/.

Uso:
    set FF8_GAME=D:\\Juegos\\FINAL FANTASY VIII Remastered\\main.zzz
    python herramientas/prepare.py
    python herramientas/prepare.py --game "D:\\...\\main.zzz"
"""
import sys, os, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zzzpatch

ENTRIES = ['data\\field.fi', 'data\\field.fl', 'data\\field.fs']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--game', default=os.environ.get('FF8_GAME'),
                    help='ruta a main.zzz (o variable FF8_GAME)')
    ap.add_argument('--out', default='ext/data')
    a = ap.parse_args()
    if not a.game or not os.path.exists(a.game):
        print('falta --game o FF8_GAME')
        return 1
    os.makedirs(a.out, exist_ok=True)
    with open(a.game, 'rb') as f:
        ents, index_len = zzzpatch.read_index(f)
        idx = {e[0].lower(): e for e in ents}
        print('main.zzz: %d entradas, indice %d bytes' % (len(ents), index_len))
        for name in ENTRIES:
            e = idx.get(name.lower())
            if e is None:
                print('no existe la entrada', name)
                return 1
            f.seek(e[1])
            data = f.read(e[2])
            dst = os.path.join(a.out, name.split('\\')[-1])
            with open(dst, 'wb') as out:
                out.write(data)
            print('%-16s %10d bytes -> %s' % (name, len(data), dst))
    return 0


if __name__ == '__main__':
    sys.exit(main())
