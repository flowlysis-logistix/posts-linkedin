"""Découpe chaque avis : partie montrée (plainte, position de la banque) et partie cachée (à partir du collège / de l'ombudsman)."""
import re,sys,json,html,collections as C
from pathlib import Path
D=Path(sys.argv[1]); U=json.loads((D/'liens.json').read_text()); import hashlib
FR=re.compile(r'\b(le|la|les|des|est|une|que|dans|pour|qui|banque|plainte)\b',re.I); NL=re.compile(r'\b(de|het|een|van|dat|niet|bank|klacht|werd|voor|zijn)\b',re.I)
num=r'^\s*(?:[IVX]+|\d+|[A-D])?\s*[.\-–:)°]*\s*'
PL=re.compile(num+r'(?:objet de |exposé de |description de )?(?:la |votre )?plainte\b.{0,40}$|'+num+r'(?:objet de la contestation|rappel des faits|exposé du litige|objet du litige|contestation).{0,60}$|'+num+r'(?:les )?faits\b.{0,40}$|'+num+r'(?:expos[ée] des faits|description de la plainte).{0,40}$',re.I)
BQ=re.compile(num+r'(?:la )?(?:position|point de vue|réponse|réaction|thèse)s? (?:de |du |des )(?:la |l.)?(?!coll|ombuds|expert).{2,60}$',re.I)
CO=re.compile(num+r'(?:la )?(?:position|avis|analyse|point de vue|appréciation)s? (?:de |du |des )(?:la |l.)?(?:coll|ombuds|expert|médiat).{0,60}$|'+num+r'(?:conclusion|avis|analyse|recommandation|discussion|appréciation)s?\b.{0,45}$',re.I)
S=[]; st=C.Counter(); ex=C.defaultdict(list)
for u in U:
    t=(D/'pages'/(hashlib.sha1(u.encode()).hexdigest()[:12]+'.html')).read_text(encoding='utf8')
    m=re.search(r'(?s)<div class="accordion adviezen-item"[^>]*>(.*?)(?:<!-- Footer|<footer|</main>)',t); 
    if not m: st['sans corps']+=1; continue
    x=re.sub(r'(?i)</(p|div|h\d|li|tr)>|<br[^>]*>','\n',m[1]); x=html.unescape(re.sub(r'<[^>]+>','',x)).replace('\xa0',' ')
    P=[re.sub(r'\s+',' ',l).strip() for l in x.split('\n')]; P=[l for l in P if l]; tx=' '.join(P)
    f,n=len(FR.findall(tx)),len(NL.findall(tx)); lg='fr' if f>2*n else 'nl' if n>2*f else 'autre'; st[lg]+=1
    if lg!='fr': continue
    ip=next((i for i,l in enumerate(P) if PL.match(l)),None)
    ib=next((i for i,l in enumerate(P) if BQ.match(l) and i>(ip or 0)),None)
    ic=next((i for i,l in enumerate(P) if CO.match(l) and i>(ib or ip or 9)),None)
    k='complet' if None not in(ip,ic) else 'manque '+','.join(a for a,b in zip(('plainte','college'),(ip,ic)) if b is None)
    st[k]+=1; d=re.search(r'\b(20[12]\d)\b',' '.join(P[:14]))
    r=dict(url=u,ref=P[0][:40],annee=d and d[1],etat=k,car=len(tx))
    c=' '.join(P[ic:] if ic else P).lower(); v=re.findall(r"(partiellement (?:non )?fondée|en partie fondée|non[- ]fondée|pas fondée|(?:déclare|est|et|recevable,?) (?:donc |dès lors |que )?fondée)",c)
    n1=lambda s:'partielle' if 'parti' in s else 'non fondée' if re.search(r'non|pas',s) else 'fondée'
    r['verdict']=n1(v[-1]) if v else None; r['verdicts_vus']=v; st['verdict '+str(r['verdict'])+(' & complet' if k=='complet' else '')]+=1
    if k=='complet': r.update(montre=P[ip:ic],cache=P[ic:],mots_montre=len(' '.join(P[ip:ic]).split()),mots_cache=len(' '.join(P[ic:]).split()))
    else: ex[k].append([l for l in P if len(l)<70][:16])
    S.append(r)
(D/'avis.json').write_text(json.dumps(S,ensure_ascii=False,indent=1),encoding='utf8')
print(dict(st)); K=[s for s in S if s['etat']=='complet']; print('annees',sorted(C.Counter(s['annee'] for s in S).items(),key=str))
q=sorted(s['mots_montre'] for s in K); print('mots montrés min/med/max',q[0],q[len(q)//2],q[-1]) if q else 0
for k,v in ex.items(): print('##',k,len(v)); [print('  ',e) for e in v[:3]]
for s in K[:3]: print('---',s['url'][-60:],'|',s['montre'][0],'|',s['cache'][0],'| FIN:',s['cache'][-1][:300])
