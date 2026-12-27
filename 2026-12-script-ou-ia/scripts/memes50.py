"""Problème 1, à charge égale : les mêmes 50 demandes, les mêmes lignes, pour le script, Sonnet et Qwen4. python memes50.py
Ajouté le 27.12.2026, après les résultats. Écrit resultats/memes50.json. Temps des IA : relevés pendant la mesure du 23.12.2026."""
import statistics as st,time,os
from commun import *
PRIX=(2.0,10.0)   # Claude Sonnet 5.6, dollars par million de jetons lus et écrits, tarif public relevé le 27.12.2026
# Jetons lus par Sonnet : non enregistrés le 23.12, relevés le 27.12.2026 en renvoyant les 50 mêmes demandes (jetons_sonnet.py).
D=delais(); N=json.load(open(R/'resultats/delais.json',encoding='utf8'))['demandes']
def calc(L):
    T=[dt.datetime.fromisoformat(re.search(r'\d{4}-\d\d-\d\d \d\d:\d\d:\d\d',l)[0]) for l in L]; g=[(b-a).total_seconds() for a,b in zip(T,T[1:])]
    return (T[-1]-T[0]).total_seconds()/86400,g.index(max(g))+1
def juste(x):
    try: j=json.loads(re.findall(r'```json\s*(\{.*?\})\s*```',x['reponse'],re.S)[-1]); d=D[x['nom'][2:]]; return abs(float(str(j['jours']).replace(',','.'))-d['jours'])<=.1 and float(j['ligne'])==d['ligne']
    except Exception: return False
essais=[]
for _ in range(20):
    t=time.perf_counter(); r={c:calc(d['lignes']) for c,d in D.items()}; essais.append(time.perf_counter()-t)
o=dict(demandes=50,evenements=sum(len(d['lignes']) for d in D.values()),total=N,script=dict(justes=sum(abs(r[c][0]-d['jours'])<=.1 and r[c][1]==d['ligne'] for c,d in D.items()),secondes=st.median(essais)))
for cle,dos,m in (('sonnet','reponses-sonnet','mesure-sonnet'),('qwen','reponses','mesure'),('qwen_rtx','reponses-rtx-2',None)):
    F=[R/dos/f'd-{c}.json' for c in D]; X=[json.load(open(f,encoding='utf8')) for f in F]; fin=[os.path.getmtime(f) for f in F]; s=[x['secondes'] for x in X]
    assert not m or sum(map(juste,X))==json.load(open(R/f'resultats/{m}.json',encoding='utf8'))['delais_ia']['les_deux'],cle   # même note que noter.py
    h=max(fin)-min(a-b for a,b in zip(fin,s)); lus=[x['usage'].get('prompt_tokens') for x in X]
    o[cle]=dict(justes=json.load(open(R/f'resultats/{m}.json',encoding='utf8'))['delais_ia']['les_deux'] if m else sum(map(juste,X)),secondes_par_demande=st.mean(s),secondes_total=h,jetons_ecrits=sum(x['usage']['completion_tokens'] for x in X),jetons_lus=sum(lus) if all(lus) else None,heures_pour_tout=h/50*N/3600)
q=sum(x['usage'].get(k) or 0 for x in json.load(open(R/'resultats/jetons-sonnet.json',encoding='utf8')) for k in ('input_tokens','cache_creation_input_tokens','cache_read_input_tokens'))
c=(q*PRIX[0]+o['sonnet']['jetons_ecrits']*PRIX[1])/1e6; o['sonnet'].update(jetons_lus=q,dollars=c,dollars_pour_tout=c/50*N)
P=R/'resultats/memes50.json'
if P.exists(): o['script']['secondes']=json.load(open(P,encoding='utf8'))['script']['secondes']   # temps du script : première mesure gardée, elle varie de quelques millisecondes
json.dump(o,open(R/'resultats/memes50.json','w',encoding='utf8'),indent=1); print(json.dumps(o,indent=1))
