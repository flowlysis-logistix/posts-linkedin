"""Les 50 demandes de crédit posées à Qwen4 sur une autre machine : python cinquante_rtx.py URL DOSSIER
Même consigne, même modèle, mêmes réglages et même charge (8 à la fois) qu'interroger.py le 23.12.2026 ; seules les demandes sont reprises.
Ajouté le 27.12.2026. Un dossier à part : les réponses du 23.12 ne bougent pas."""
import sys,time,concurrent.futures as F
sys.argv=[sys.argv[0],sys.argv[1],'8',sys.argv[2]]
import interroger as I
T=[x for x in I.T if x[0].startswith('d-')]; assert len(T)==50 and I.O.name!='reponses'
I.O.mkdir(exist_ok=True); t0=time.time()
with F.ThreadPoolExecutor(8) as ex: r=list(ex.map(I.un,T))
print({x:r.count(x) for x in set(r)},round(time.time()-t0,1),'s')
