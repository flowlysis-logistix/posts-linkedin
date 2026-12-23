import json,gzip,random,re,datetime as dt
from pathlib import Path
R=Path(__file__).resolve().parent.parent; HORS={'a020','a045','a099'}
S={s['id']:s for s in json.load(open(R/'donnees/ombudsfin/cas.json',encoding='utf8')) if s['id'] not in HORS}
V={v['id']:v for k in range(1,5) for v in json.load(open(R/f'verites/lot{k}.json',encoding='utf8')) if v['id'] not in HORS}
M={'fondée':'client','non fondée':'banque','partielle':'partage'}
NETS={i for i in S if not V[i]['doute'] and M.get(S[i]['verdict'],V[i]['issue'])==V[i]['issue']}
N=lambda t:re.sub(r'\W+',' ',t).lower().strip()
def delais():
    C=json.load(gzip.open(R/'resultats/delais-cas.json.gz','rt',encoding='utf8')); ids=random.Random(20261223).sample(sorted(C),50); P=dt.datetime.fromisoformat; o={}
    for c in ids:
        e=[(P(a.replace('Z','+00:00')).replace(tzinfo=None),n,l) for a,n,l in C[c]]; e.sort(key=lambda x:x[0]); g=[(b[0]-a[0]).total_seconds() for a,b in zip(e,e[1:])]; k=g.index(max(g))
        o[c]=dict(lignes=[f'{i+1}. {a:%Y-%m-%d %H:%M:%S} | {n} [{l}]' for i,(a,n,l) in enumerate(e)],jours=(e[-1][0]-e[0][0]).total_seconds()/86400,ligne=k+1,attente=g[k]/86400)
    return o
