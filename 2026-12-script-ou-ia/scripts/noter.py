import sys,math,collections as C
from commun import *
O=Path(sys.argv[1]) if len(sys.argv)>1 else R/'reponses'; ids=sorted(S)
txt={i:' '.join(S[i]['montre']) for i in ids}; ver={i:V[i]['issue'] for i in ids}
def cles(t):
    t=t.lower(); c=len(re.findall(r"erreur|n.a pas (?:été )?inform|sans (?:son |leur )?(?:autorisation|accord)|vol[ée]?\b|fraud|faux|retard|refus",t)); b=len(re.findall(r"négligen|conditions générales|règlement|code secret|signé|prescri|tardi|contrat prévoit|conformément",t))
    return 'client' if c>b else 'banque' if b>c else 'partage'
mots={i:set(N(txt[i]).split()) for i in ids}
def bayes(i):
    A=[j for j in ids if j!=i]; n=C.Counter(ver[j] for j in A); df={k:C.Counter(w for j in A if ver[j]==k for w in mots[j]) for k in n}; voc=C.Counter(w for j in A for w in mots[j]); voc=[w for w,x in voc.items() if 5<=x<=.6*len(A)]
    return max(n,key=lambda k:math.log(n[k])+sum(math.log(((df[k][w]+1)/(n[k]+2)) if w in mots[i] else 1-(df[k][w]+1)/(n[k]+2)) for w in voc))
ref={'toujours client':{i:'client' for i in ids},'mots-clés':{i:cles(txt[i]) for i in ids},'Bayes naïf':{i:bayes(i) for i in ids}}
def lire(f):
    if not f.exists(): return None
    d=json.loads(f.read_text(encoding='utf8')); m=re.findall(r'\{[^{}]*\}',d['reponse']); 
    try: j=json.loads(m[-1],strict=False)
    except Exception:      # guillemets non échappés dans la citation : on lit champ par champ, dans le dernier bloc
        z=d['reponse'][d['reponse'].rfind('{'):]; j={k:x[1].strip() for k in ('issue','raison','citation','jours','ligne') if (x:=re.search(rf'"{k}"\s*:\s*"?(.*?)"?\s*(?:,\s*"\w+"\s*:|\}}|$)',z,re.S))}
    if isinstance(j.get('issue'),str): j['issue']=j['issue'].strip().lower()
    return {**d,'j':j}
def wil(k,n): p=k/n;z=1.96;d=1+z*z/n;c=(p+z*z/2/n)/d;h=z*math.sqrt(p*(1-p)/n+z*z/4/n/n)/d;return [round(100*(c-h),1),round(100*(c+h),1)]
def mcn(a,b,I): x=sum(a[i]==ver[i]!=b[i] for i in I);y=sum(b[i]==ver[i]!=a[i] for i in I);n=x+y;return x,y,min(1,2*sum(math.comb(n,k) for k in range(min(x,y)+1))/2**n) if n else 1
L={i:lire(O/f'{i}-g1.json') for i in ids}; man=[i for i in ids if L[i] is None]; ia={i:(L[i] or {}).get('j',{}).get('issue') for i in ids}
r=dict(avis=len(ids),nets=len(NETS),manquants=len(man)); outils={**ref,**({} if len(man)==len(ids) else {'IA':ia})}
for nom,p in outils.items():
    k=sum(p[i]==ver[i] for i in ids); q=sum(p[i]==ver[i] for i in NETS); r[nom]=dict(juste=k,pct=round(100*k/len(ids),1),ic95=wil(k,len(ids)),nets_pct=round(100*q/len(NETS),1),par_issue={v:f"{sum(p[i]==v==ver[i] for i in ids)}/{sum(ver[i]==v for i in ids)}" for v in ('client','banque','partage')})
if 'IA' in outils:
    m=max(ref,key=lambda n:r[n]['juste']); x,y,p=mcn(ia,ref[m],ids); r['test']=dict(contre=m,ia_seule=x,ref_seule=y,p=p,conclusion='IA utile' if p<.05 and x>y else 'non prouvé')
    th={i:((lire(O/f'{i}-theme.json') or {}).get('j') or {}).get('issue') for i in ids}; x,y,p2=mcn(ia,th,ids); r['theme_seul']=dict(pct=round(100*sum(th[i]==ver[i] for i in ids)/len(ids),1),dossier_seul=x,theme_seul=y,p=p2)
    for nom,G in {'2009-2012':lambda i:S[i]['annee'] and S[i]['annee']<='2012','2013-2017':lambda i:S[i]['annee'] and '2013'<=S[i]['annee']<='2017','2018-2025':lambda i:S[i]['annee'] and S[i]['annee']>='2018','sans date':lambda i:not S[i]['annee']}.items():
        g=[i for i in ids if G(i)]; r.setdefault('par_periode',{})[nom]=f"{sum(ia[i]==ver[i] for i in g)}/{len(g)}"
    jt=sorted((L[i]['usage'] or {}).get('completion_tokens',0) for i in ids if L[i]); r['jetons_ecrits']=dict(moyenne=round(sum(jt)/len(jt)),mediane=jt[len(jt)//2])
    r['confusion']={f'{a} -> {b}':n for (a,b),n in C.Counter((ver[i],ia[i]) for i in ids).items()}
    r['citations_exactes']=sum(bool(L[i]) and len(N(str(L[i]['j'].get('citation',''))))>10 and N(str(L[i]['j'].get('citation',''))) in N(txt[i]) for i in ids)
    sec=sorted(L[i]['secondes'] for i in ids if L[i]); r['secondes']=dict(mediane=sec[len(sec)//2],max=sec[-1]); r['coupees']=[i for i in ids if L[i] and L[i]['fin']!='stop']
    st=[i for i in ids if (O/f'{i}-g2.json').exists() and (O/f'{i}-g3.json').exists()]; r['stabilite']=dict(n=len(st),identiques=sum(len({ia[i]}|{lire(O/f'{i}-g{g}.json')['j'].get('issue') for g in (2,3)})==1 for i in st))
    D=delais(); d=[(c,lire(O/f'd-{c}.json')) for c in D]; d=[(c,x) for c,x in d if x]
    def num(v):
        try: return float(str(v).replace(',','.'))
        except ValueError: return -9
    r['delais_ia']=dict(n=len(d),jours=sum(abs(num(x['j'].get('jours'))-D[c]['jours'])<=.1 for c,x in d),ligne=sum(num(x['j'].get('ligne'))==D[c]['ligne'] for c,x in d),les_deux=sum(abs(num(x['j'].get('jours'))-D[c]['jours'])<=.1 and num(x['j'].get('ligne'))==D[c]['ligne'] for c,x in d))
(R/'resultats/mesure.json' if len(sys.argv)<2 else O/'mesure.json').write_text(json.dumps(r,ensure_ascii=False,indent=1),encoding='utf8'); print(json.dumps(r,ensure_ascii=False,indent=1))
