import json,sys,io
p=sys.argv[1]; raw=io.open(p,encoding='utf-8').read()
i=raw.find('{"research"')
if i<0:
    j=json.loads(raw); d=j.get('result',j)
    if isinstance(d,str): d=json.loads(d)
else:
    d,_=json.JSONDecoder().raw_decode(raw[i:])
v={x['id']:x for x in d['verdicts']}
from collections import Counter
print('verdicts',Counter(x['verdict'] for x in d['verdicts']),'missing',d['missing_angles'],'unverified',d['unverified_batches'])
part=sys.argv[2]
for r in d['research']:
    if r['key'] not in part.split(','): continue
    print('\n=====',r['key'])
    for n,f in enumerate(r['findings'],1):
        k=f"{r['key']}-{n}"; x=v.get(k,{})
        print(f"\n[{k}] {f['strength']} / {x.get('verdict','unchecked')}\nCLAIM {f['claim']}\nRULE {f['design_rule']}")
        if x.get('corrected_claim'): print('FIX',x['corrected_claim'])
    print('\nAVOID'); [print('-',a) for a in r['avoid']]
    print('\nVERDICT',r['verdict_on_working_idea'])
