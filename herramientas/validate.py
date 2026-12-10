import sys, os, json, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(os.path.dirname(HERE))
import ff8codec as C

DYNAMIC = re.compile(r'\{(Name|Var|Icon|GF|Loc|Cur|Val)[0-9A-F]{2}\}')
_JPCODE = {'03': 'Name', '04': 'Var', '05': 'Icon', '06': 'Color',
           '09': 'Wait', '0a': 'Val', '0c': 'GF', '0e': 'Loc'}


def jp_dynamic(jp):
    """Dynamic tokens present in the JP source (hex codes -> token names)."""
    out = []
    for code, arg in re.findall(r'\{x(03|04|05|06|09|0a|0c|0e)([0-9A-Fa-f]{2})\}', jp):
        out.append('%s%s' % (_JPCODE[code], arg.upper()))
    return sorted(set(out))


def check(field, verbose=True):
    rows = {}
    with open('out/corpus.jsonl', encoding='utf-8') as fp:
        for r in json.load(fp):
            if r['f'] == field:
                rows[r['i']] = r
    path = 'traduccion/%s.json' % field
    if not os.path.exists(path):
        path = 'out/trans/%s.json' % field
    if not os.path.exists(path):
        return ['missing translation file'], []
    with open(path, encoding='utf-8') as fp:
        tr = json.load(fp)
    orig = [r for i, r in sorted(rows.items())]
    errs = []
    warns = []
    if len(tr) != len(orig):
        errs.append('%d translations vs %d messages' % (len(tr), len(orig)))
        return errs
    for i, (s, r) in enumerate(zip(tr, orig)):
        if s.strip() == '' and r['jp'].strip() != '' and r['es'].strip() != '':
            errs.append('msg %d empty' % i)
            continue
        try:
            b = C.enc_west(s)
        except Exception as e:
            errs.append('msg %d: %s' % (i, e))
            continue
        # dynamic tokens must match original ES; Loc IDs may be corrected
        old = DYNAMIC.findall(r['es'])
        new = DYNAMIC.findall(s)
        old_loc = [t for t in old if t.startswith('Loc')]
        new_loc = [t for t in new if t.startswith('Loc')]
        old_other = sorted(set(t for t in old if not t.startswith('Loc')))
        new_other = sorted(set(t for t in new if not t.startswith('Loc')))
        jp_other = jp_dynamic(r['jp'])
        jp_names = sorted(set(re.sub(r'[0-9A-F]{2}$', '', t) for t in jp_other))
        if old_other != new_other:
            # ES may have dropped/added a token; accept if the JP source
            # itself contains the tokens we used.
            if jp_names == new_other:
                warns.append('msg %d: tokens follow JP not ES %s -> %s'
                             % (i, old_other, new_other))
            elif set(old_other) <= set(new_other) and all(
                    t.startswith('Name') for t in set(new_other) - set(old_other)):
                warns.append('msg %d: added name token %s' % (i, new_other))
            else:
                errs.append('msg %d: dynamic tokens %s -> %s' % (i, sorted(old), sorted(new)))
        elif len(old_loc) != len(new_loc):
            jp_loc = [t for t in jp_other if t.startswith('Loc')]
            if len(jp_loc) == len(new_loc):
                warns.append('msg %d: Loc count follows JP %d -> %d'
                             % (i, len(old_loc), len(new_loc)))
            else:
                errs.append('msg %d: dynamic tokens %s -> %s' % (i, sorted(old), sorted(new)))
        elif old_loc != new_loc:
            warns.append('msg %d: Loc token changed %s -> %s' % (i, old_loc, new_loc))
        if len(b) + 1 > len(C.enc_west(r['es'])) + 40:
            warns.append('msg %d: %d bytes vs orig %d' % (i, len(b), len(C.enc_west(r['es']))))
        for ln in re.sub(r'\{[^}]*\}', '', s.replace('{NewPage}', '\n')).split('\n'):
            if len(ln) > 46:
                warns.append('msg %d: long line (%d): %s' % (i, len(ln), ln[:50]))
    if verbose:
        for e in errs[:40]:
            print('ERR ', e)
        for w in warns[:20]:
            print('WARN', w)
    return errs, warns


if __name__ == '__main__':
    for f in sys.argv[1:]:
        e, w = check(f)
        print('%s: %d errors, %d warnings' % (f, len(e), len(w)))
