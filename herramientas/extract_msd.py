import sys, os, json, struct, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(os.path.dirname(HERE))
from fslib import open_archive, Archive

os.makedirs('out/msd_raw', exist_ok=True)
outer=open_archive('ext/data/field')
names=[os.path.basename(n.replace('\\','/')).lower() for n in outer.names]
by={n:i for i,n in enumerate(names)}

fields=[n[:-3] for n in names if n.endswith('.fs')]
stats={'fields':0,'msd':0,'missing':[],'failed':[]}
manifest=[]
for idx,base in enumerate(fields):
    if base+'.fl' not in by or base+'.fi' not in by:
        continue
    try:
        fl=outer.get(base+'.fl'); fi=outer.get(base+'.fi')
        fsdata=outer.get(base+'.fs')
        a=Archive(fi,fl,fsdata)
    except Exception as e:
        stats['missing'].append((base,str(e))); continue
    stats['fields']+=1
    got={}
    for nm in a.names:
        bn=os.path.basename(nm.replace('\\','/')).lower()
        if bn.endswith('.msd'):
            m=re.match(r'^(.*?)(?:_(jp|es|en|fr|it|de))?\.msd$',bn)
            if not m: continue
            key,lang=m.group(1),m.group(2) or 'base'
            try:
                d=a.get(bn)
            except Exception as e:
                stats['failed'].append((base,bn,str(e)))
                continue
            if len(d)>0:
                got[key+'.'+lang]=d
    if not got: continue
    outdir=os.path.join('out/msd_raw',base)
    os.makedirs(outdir,exist_ok=True)
    for k,d in got.items():
        with open(os.path.join(outdir,k+'.msd'),'wb') as fp:
            fp.write(d)
        stats['msd']+=1
    manifest.append({'field':base,'files':list(got.keys())})
    if idx%100==0: print(idx,base,flush=True)

with open('out/manifest.json','w',encoding='utf-8') as fp:
    json.dump(manifest,fp,indent=0)
print(stats['fields'],'fields',stats['msd'],'msd')
print('missing fields',len(stats['missing']))
if stats['failed']:
    print('msd que no se pudieron leer',len(stats['failed']))
    for base,bn,why in stats['failed'][:10]:
        print('  ',base,bn,why)
