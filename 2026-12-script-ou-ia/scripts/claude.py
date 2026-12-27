"""Repère Claude Sonnet 5.6 par l'abonnement : mêmes consignes que interroger.py. Relançable. python claude.py [--un]"""
import sys,os,json,time,subprocess,shutil,tempfile,concurrent.futures as F
from pathlib import Path
A=sys.argv[1:]; sys.argv=sys.argv[:1]
import interroger as Q
from commun import R
M='claude-sonnet-5-6'; O=R/'reponses-sonnet'; O.mkdir(exist_ok=True); X=shutil.which('claude'); W=tempfile.mkdtemp(); arret=[]
E={**os.environ,'CLAUDE_CONFIG_DIR':str(Path.home()/'.claude')}
def un(x):
    nom,c,t,g=x; f=O/(nom.replace('/','_')+'.json')
    if f.exists(): return 'déjà'
    if arret: return 'arrêté'
    for k in range(3):
        t0=time.time()
        try:
            p=subprocess.run([X,'-p','--safe-mode','--model',M,'--tools','','--no-session-persistence','--system-prompt','Réponds à la question posée.','--output-format','json'],input=c.format(t=t),capture_output=True,text=True,encoding='utf8',env=E,cwd=W,timeout=600,creationflags=0x08000000)
            d=json.loads(p.stdout)
            if d.get('is_error'): raise RuntimeError(str(d.get('result'))[:200])
            if M not in d.get('modelUsage',{}): raise RuntimeError('modèle servi '+str(list(d.get('modelUsage',{}))))
            f.write_text(json.dumps(dict(nom=nom,modele=list(d['modelUsage']),reponse=d['result'],fin='stop',usage=dict(completion_tokens=d['usage']['output_tokens']),secondes=time.time()-t0),ensure_ascii=False),encoding='utf8'); return 'ok'
        except Exception as e:
            err=str(e)[:200]
            if 'limit' in err.lower(): arret.append(err); break
            time.sleep(5)
    return f'ÉCHEC {nom} {err}'
T=Q.T   # -g2 et -g3 (stabilité) : ajoutés le 24.12.2026 ; sans graine, deux appels neufs de plus
def main():
    if '--un' in A: print(un(T[0])); sys.exit()
    t0=time.time()
    with F.ThreadPoolExecutor(6) as ex:
        for k,r in enumerate(ex.map(un,T),1):
            if k%25==0 or r.startswith('ÉCHEC'): print(k,'/',len(T),r,round(time.time()-t0),'s',flush=True)
    print('fini',len(list(O.glob('*-g1.json'))),len(list(O.glob('d-*.json'))),len(list(O.glob('*-theme.json'))),arret)
if __name__=='__main__': main()
