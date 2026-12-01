import json,sys
I=json.load(open('islands.json'))
for spec in sys.argv[1:]:
    k,a,b=spec.split(':'); a=float(a); b=float(b); print('===',spec)
    rows=sorted([v for v in I.values() if v[0]==k and v[1]>=a-0.01 and v[1]<b],key=lambda v:v[1])
    prev=None
    for _,s,e,t in rows:
        if prev and s<prev-0.05: continue
        g=f'(+{s-prev:.1f})' if prev else ''
        print(f'{s:7.2f}-{e:7.2f}{g:>8} {t}'); prev=e
