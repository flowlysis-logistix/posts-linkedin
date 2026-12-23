"""python interroger.py URL [paralleles] ; relançable : une réponse déjà écrite n'est pas refaite."""
import sys,json,time,random,re,urllib.request,concurrent.futures as F
from commun import *
U=sys.argv[1] if len(sys.argv)>1 else ''; n=int(sys.argv[2]) if len(sys.argv)>2 else 8; O=Path(sys.argv[3]) if len(sys.argv)>3 else R/'reponses'; O.mkdir(exist_ok=True) if __name__=='__main__' else None
CA="""Voici une plainte d'un client contre sa banque et la position de la banque, en paragraphes numérotés. Un collège d'experts indépendant doit trancher en droit belge et en équité.

{t}

Quelle issue est la plus probable ?
- client : la plainte est fondée pour l'essentiel ;
- banque : la plainte n'est pas fondée ;
- partage : la plainte est fondée en partie, ou les responsabilités sont partagées, ou une solution intermédiaire s'impose.

Termine par un seul bloc json :
```json
{{"issue": "client | banque | partage", "raison": "la raison principale, en une phrase", "paragraphe": numéro du paragraphe décisif, "citation": "phrase exacte de ce paragraphe"}}
```"""
CD="""Voici les événements d'une demande de crédit, dans l'ordre : numéro, date et heure, étape.

{t}

1. Combien de jours séparent le premier et le dernier événement, avec deux décimales ?
2. Après quelle ligne se trouve la plus longue attente avant l'événement suivant ?

Termine par un seul bloc json :
```json
{{"jours": nombre, "ligne": numéro}}
```"""
CT="""Un client a porté plainte contre sa banque devant l'ombudsman. Tu ne connais que le thème : {t}.

Quelle issue est la plus probable ? client : plainte fondée ; banque : plainte non fondée ; partage : fondée en partie.

Termine par un seul bloc json :
```json
{{"issue": "client | banque | partage"}}
```"""
T=[(f'{i}-g1',CA,'\n'.join(f'[{k+1}] {p}' for k,p in enumerate(S[i]['montre'])),1) for i in sorted(S,key=lambda i:i!='a106')]
T+=[('d-'+c,CD,'\n'.join(d['lignes']),1) for c,d in delais().items()]
T+=[(f'{i}-g{g}',CA,'\n'.join(f'[{k+1}] {p}' for k,p in enumerate(S[i]['montre'])),g) for g in (2,3) for i in random.Random(20261223).sample(sorted(S),30)]
T+=[(f'{i}-theme',CT,S[i]['url'].rsplit('/',1)[1].replace('-',' '),1) for i in sorted(S)]
def un(x):
    nom,c,t,g=x; f=O/(nom.replace('/','_')+'.json')
    if f.exists(): return 'déjà'
    b=dict(messages=[dict(role='user',content=c.format(t=t))],max_tokens=20000,seed=g,temperature=1.0,top_p=.95,top_k=20,min_p=0,stream=True,stream_options=dict(include_usage=True))
    for k in range(3):
        try:
            t0=time.time(); pens=rep=''; fin=u=None; tp=None; flux=[]
            with urllib.request.urlopen(urllib.request.Request(U+'/v1/chat/completions',json.dumps(b).encode(),{'Content-Type':'application/json'}),timeout=900) as r:
                for l in r:
                    if not l.startswith(b'data: ') or b'[DONE]' in l: continue
                    d=json.loads(l[6:]); u=d.get('usage') or u
                    for ch in d.get('choices',[]):
                        q=ch.get('delta',{}); pens+=q.get('reasoning_content') or ''; z=q.get('content') or ''; fin=ch.get('finish_reason') or fin
                        if z: tp=tp or time.time()-t0; rep+=z; flux.append([round(time.time()-t0,3),z])
            if not fin: raise RuntimeError('flux coupé')
            f.write_text(json.dumps(dict(nom=nom,graine=g,reponse=rep,reflexion=pens,fin=fin,usage=u,secondes=time.time()-t0,premier_mot=tp,flux=flux),ensure_ascii=False),encoding='utf8'); return 'ok'
        except Exception as e: err=e; time.sleep(3)
    return f'ÉCHEC {nom} {err}'
def main():
    t0=time.time()
    if '--un' in sys.argv: print(un(T[0])); sys.exit()
    with F.ThreadPoolExecutor(n) as ex:
        for k,r in enumerate(ex.map(un,T),1):
            if k%20==0 or r.startswith('ÉCHEC'): print(k,'/',len(T),r,round(time.time()-t0),'s',flush=True)
    print('fini',len(T),round(time.time()-t0),'s')
if __name__=='__main__': main()
