import sys, os, json, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(os.path.dirname(HERE))
import ff8codec as C

LANGS = ['jp', 'es', 'en']
with open('out/manifest.json', encoding='utf-8') as fp:
    MANIFEST = json.load(fp)
by_field = {m['field']: set(m['files']) for m in MANIFEST}

rows = []
mismatch = 0
for base in sorted(by_field):
    d = 'out/msd_raw/' + base
    texts = {}
    for lg in LANGS:
        fn = base + '.' + lg + '.msd'
        p = os.path.join(d, fn)
        if os.path.exists(p):
            with open(p, 'rb') as fp:
                texts[lg] = C.msd_texts(fp.read())
        else:
            texts[lg] = None
    if texts['jp'] is None:
        continue
    if len(set(len(v) for v in texts.values() if v is not None)) > 1:
        mismatch += 1
    for i in range(len(texts['jp'])):
        jp = C.dec_jp(texts['jp'][i]) if texts['jp'] else ''
        es = C.dec_west(texts['es'][i]) if texts['es'] and i < len(texts['es']) else ''
        en = C.dec_west(texts['en'][i]) if texts['en'] and i < len(texts['en']) else ''
        rows.append({'f': base, 'i': i, 'jp': jp, 'es': es, 'en': en})

with open('out/corpus.jsonl', 'w', encoding='utf-8') as fp:
    json.dump(rows, fp, ensure_ascii=False, indent=0)
print('rows', len(rows), 'fields', len(by_field), 'count-mismatch fields', mismatch)
nonempty = [r for r in rows if r['jp'].strip()]
print('non-empty jp', len(nonempty))
jpchars = sum(len(re.sub(r'\{[^}]*\}', '', r['jp'])) for r in nonempty)
eschars = sum(len(r['es']) for r in nonempty)
print('jp chars (no tokens)', jpchars, 'es chars', eschars)
# jp placeholder rate
tok = sum(len(re.findall(r'\{Jp\d+\}', r['jp'])) for r in rows)
alltok = sum(len(re.findall(r'\{[^}]*\}', r['jp'])) for r in rows)
print('Jp placeholders', tok, 'all tokens', alltok)
# distribution by size
sizes = sorted((len(re.sub(r'\{[^}]*\}', '', r['jp'])) for r in nonempty), reverse=True)
print('largest msgs', sizes[:10], 'median', sizes[len(sizes)//2])
