"""Cas 1, suite : à qui profite l'attente après l'offre ? Par issue du dossier, retours du client, relances. Aucune IA."""
import json,gzip,datetime as dt,collections as C,statistics as S
d=json.load(gzip.open('resultats/delais-cas.json.gz','rt',encoding='utf-8'))
P=lambda s:dt.datetime.fromisoformat(s.replace('Z','+00:00'))
J=lambda a,b:(b-a).total_seconds()/86400
R=C.defaultdict(lambda:dict(n=0,total=0.,offre=0.,incomplet=0.,valid=0.)); tot=0
ret=C.Counter(); ann=C.Counter(); nenv=0; gap=C.defaultdict(list); inc=C.defaultdict(lambda:[0,0.,0]); rep=C.defaultdict(lambda:[0,0])
silence=[]; dj=[]; sans=C.Counter()
for ev in d.values():
    e=sorted(((P(t),a,l) for t,a,l in ev),key=lambda x:x[0]); noms=[a for _,a,_ in e]
    iss=next((a for a in ('A_Pending','A_Denied','A_Cancelled') if a in noms),'en cours')
    r=R[iss]; r['n']+=1; r['total']+=J(e[0][0],e[-1][0]); tot+=J(e[0][0],e[-1][0])
    A=[x for x in e if x[1].startswith('A_')]
    for x,y in zip(A,A[1:]+[(e[-1][0],'fin','')]):
        k={'A_Complete':'offre','A_Incomplete':'incomplet','A_Validating':'valid'}.get(x[1])
        if k: r[k]+=J(x[0],y[0])
    ni=noms.count('A_Incomplete'); q=inc[min(ni,3)]
    if iss=='A_Pending': q[0]+=1; q[1]+=J(e[0][0],e[-1][0])
    t0=next((t for t,a,_ in e if a=='A_Complete'),None)
    if t0 is None: continue
    nenv+=1
    v=next((t for t,a,_ in e if a=='A_Validating' and t>=t0),None)
    fin=v or e[-1][0]
    if v: dj.append(J(t0,v))
    # contacts : reprises de la tâche « appeler après l'offre » entre l'envoi et le retour
    c=[t for t,a,l in e if a=='W_Call after offers' and l in('start','resume') and t0<t<=fin]
    jours=sorted({t.date() for t in c if J(t0,t)>0.5})
    if v is None and iss=='A_Cancelled':
        x=next(t for t,a,_ in e if a=='A_Cancelled'); ann[min(int(J(t0,x)//5)*5,60)]+=1
        sans[min(len(jours),4)]+=1; silence.append(J(max([t0]+[t for t in c if t<=x]),x))
print('total jours',round(tot))
for k,r in R.items(): print(k,r['n'],{a:round(100*b/tot,1) for a,b in r.items() if a!='n'},'durée moy',round(r['total']/r['n'],1))
dj.sort(); print('offres complètes',nenv,'retours client',len(dj),'médiane',round(S.median(dj),1),{j:round(100*sum(x<=j for x in dj)/len(dj),1) for j in(3,7,10,14,20,30)})
print('annulés sans retour',sum(ann.values()),dict(sorted(ann.items())))
print('jours de relance avant annulation',dict(sorted(sans.items())),'silence final médian',round(S.median(silence),1),'moy',round(S.mean(silence),1))
print('acceptés par nb de passages incomplets (3=3+)',{k:(v[0],round(v[1]/v[0],1)) for k,v in sorted(inc.items()) if v[0]})
# chiffres repris dans le rapport
from math import lgamma,exp,log
cdf=lambda k,n,p:sum(exp(lgamma(n+1)-lgamma(i+1)-lgamma(n-i+1)+i*log(p)+(n-i)*log(1-p)) for i in range(k+1))
kmax=max(k for k in range(60) if cdf(k,500,.05)<=.05)   # désaccords permis sur 500 pour prouver un accord d'au moins 95 %, à 95 % (binomiale exacte)
acc=sum(v[0] for v in inc.values())
o=dict(demandes=len(d),annulees=R['A_Cancelled']['n'],part_offre_annulees=R['A_Cancelled']['offre']/tot,annulees_sans_retour=sum(ann.values()),entre_30_et_35_jours=ann[30],un_seul_jour_de_relance=sans[1],aucune_relance=sans[0],
    retours=len(dj),retour_median_j=S.median(dj),retours_14_j=sum(x<=14 for x in dj)/len(dj),accordees=acc,accordees_incompletes=1-inc[0][0]/acc,duree_par_passages_incomplets={str(k):v[1]/v[0] for k,v in sorted(inc.items())},
    test=dict(dossiers=500,desaccords_max=kmax,accords_min=500-kmax,chance_de_reussir={str(a):cdf(kmax,500,1-a) for a in(.99,.98,.97,.96,.95)}))
json.dump(o,open('resultats/que-faire.json','w',encoding='utf8'),indent=1); print(json.dumps(o,indent=1))
# simulation : clore sans retour au jour N
for N in (14,20,25):
    g=0;p=0
    for ev in d.values():
        e=sorted(((P(t),a) for t,a,_ in ev)); t0=next((t for t,a in e if a=='A_Complete'),None)
        if t0 is None: continue
        v=next((t for t,a in e if a=='A_Validating' and t>=t0),None)
        if v is None or J(t0,v)>N: g+=max(0,J(t0,e[-1][0])-N) if v is None else 0; p+= v is not None
    print('clore au jour',N,'part du temps',round(100*g/tot,1),'retours tardifs touchés',p,round(100*p/len(dj),1))
