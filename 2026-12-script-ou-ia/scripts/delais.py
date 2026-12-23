"""Cas 1 : temps entre deux événements consécutifs d'une même demande, somme par étape. Aucune IA."""
import gzip,json,sys,time,datetime as dt,collections as C,xml.etree.ElementTree as ET,zipfile
t0=time.time(); src,out=sys.argv[1:3]
z=zipfile.ZipFile(src); f=gzip.open(z.open('BPI Challenge 2017.xes.gz'))
cas={}; n=0; tag=lambda e:e.tag.rsplit('}',1)[-1]
for _,e in ET.iterparse(f):
    if tag(e)!='trace': continue
    cid=None; ev=[]
    for x in e:
        if tag(x)=='string' and x.get('key')=='concept:name': cid=x.get('value')
        if tag(x)=='event':
            d={y.get('key'):y.get('value') for y in x}
            ev.append((d['time:timestamp'],d['concept:name'],d.get('lifecycle:transition','')))
    cas[cid]=ev; n+=len(ev); e.clear()
P=lambda s:dt.datetime.fromisoformat(s.replace('Z','+00:00'))
tr=C.defaultdict(list); etat=C.defaultdict(float); durees=[]; desordre=0
for ev in cas.values():
    T=[P(a) for a,_,_ in ev]; desordre+=any(b<a for a,b in zip(T,T[1:]))
    o=sorted(range(len(ev)),key=lambda i:T[i]); durees.append((T[o[-1]]-T[o[0]]).total_seconds()/86400)
    for i,j in zip(o,o[1:]): tr[(ev[i][1]+' ['+ev[i][2]+']',ev[j][1]+' ['+ev[j][2]+']')].append((T[j]-T[i]).total_seconds()/86400)
    # par statut A_ : durée jusqu'au statut A_ suivant (seconde façon, indépendante des étapes de travail)
    A=[i for i in o if ev[i][1].startswith('A_')]
    for i,j in zip(A,A[1:]): etat[ev[i][1]]+=(T[j]-T[i]).total_seconds()/86400
    if A: etat[ev[A[-1]][1]+' (dernier statut)']+=(T[o[-1]]-T[A[-1]]).total_seconds()/86400
durees.sort(); tot=sum(durees); s=sum(sum(v) for v in tr.values())
r=dict(demandes=len(cas),evenements=n,traces_desordonnees=desordre,duree_mediane_j=durees[len(durees)//2],duree_moyenne_j=tot/len(durees),total_jours=tot,controle_somme=s,
 transitions=[dict(de=a,vers=b,jours=sum(v),part=sum(v)/tot,n=len(v),mediane=sorted(v)[len(v)//2]) for (a,b),v in sorted(tr.items(),key=lambda x:-sum(x[1]))[:15]],
 statuts=[dict(statut=k,jours=v,part=v/tot) for k,v in sorted(etat.items(),key=lambda x:-x[1])],secondes=time.time()-t0)
json.dump(r,open(out,'w',encoding='utf8'),ensure_ascii=False,indent=1); json.dump(cas,gzip.open(out.replace('.json','-cas.json.gz'),'wt',encoding='utf8'))
print(json.dumps(r,ensure_ascii=False,indent=0)[:5000])
