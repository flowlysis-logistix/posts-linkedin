"""Jetons lus et écrits par Sonnet sur les 50 demandes, relevés le 27.12.2026 (non enregistrés le 23.12). N'altère aucune réponse du test.
Écrit resultats/jetons-sonnet.json. python jetons_sonnet.py"""
import sys,os,json,time,subprocess,concurrent.futures as F
sys.argv=sys.argv[:1]
import claude as C
T=[x for x in C.T if x[0].startswith('d-')]; assert len(T)==50
def un(x):
    nom,c,t,_=x; t0=time.time()
    p=subprocess.run([C.X,'-p','--safe-mode','--model',C.M,'--tools','','--no-session-persistence','--system-prompt','Réponds à la question posée.','--output-format','json'],input=c.format(t=t),capture_output=True,text=True,encoding='utf8',env=C.E,cwd=C.W,timeout=100,creationflags=0x08000000)
    d=json.loads(p.stdout); assert not d.get('is_error') and list(d['modelUsage'])==[C.M],(nom,str(d.get('result'))[:150],list(d.get('modelUsage',{})))
    return dict(nom=nom,usage=d['usage'],cout=d.get('total_cost_usd'),reponse=d['result'],secondes=time.time()-t0)
if __name__=='__main__':
    t0=time.time()
    with F.ThreadPoolExecutor(6) as ex: R=list(ex.map(un,T))
    json.dump(R,open(C.R/'resultats/jetons-sonnet.json','w',encoding='utf8'),ensure_ascii=False,indent=1); print(len(R),round(time.time()-t0,1),'s')
