"""Télécharge la liste et chaque avis (4 à la fois) ; relançable : un fichier déjà là n'est pas repris."""
import re,sys,json,time,hashlib,urllib.request,concurrent.futures as F
from pathlib import Path
D=Path(sys.argv[1]); P=D/'pages'; P.mkdir(exist_ok=True); L='https://www.ombudsfin.be/fr/publications/avis-du-college'; t0=time.time()
def get(u):
    for k in range(2):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=20).read().decode('utf8','replace')
        except Exception as e: err=e; time.sleep(1)
    return None
def liens(t): return list(dict.fromkeys(re.findall(r'href="(https://www\.ombudsfin\.be/fr/avis-du-college/[^"#?]+)"',t or '')))
p1=get(L); print(re.findall(r'(\d+)[^<\d]{0,12}(?:résultats|results)',p1)[:2]); n=max(map(int,re.findall(r'page=(\d+)',p1)))
with F.ThreadPoolExecutor(4) as ex:
    R=[p1]+list(ex.map(lambda i:get(f'{L}?page={i}'),range(2,n+1)))
    print('pages de liste',n,'échecs',sum(r is None for r in R)); U=list(dict.fromkeys(u for r in R for u in liens(r)))
    (D/'liens.json').write_text(json.dumps(U,indent=0)); print('liens',len(U),round(time.time()-t0),'s',flush=True)
    def un(u):
        f=P/(hashlib.sha1(u.encode()).hexdigest()[:12]+'.html')
        if f.exists() or time.time()-t0>85: return f.exists()
        t=get(u)
        if t: f.write_text(t,encoding='utf8')
        return bool(t)
    ok=list(ex.map(un,U))
print('avis présents',sum(ok),'sur',len(U),round(time.time()-t0),'s')
