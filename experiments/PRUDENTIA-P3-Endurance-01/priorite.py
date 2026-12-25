"""Décision sur votes synthétiques. Aucune entrée de vérité, ni de type de cas."""
from math import exp
def proba(u):return 1/(1+exp(-u/100))
def classe(x):return int(x>=0)
def publier(p,b):return b if b!=None and (p if b else 1-p)>=.60 else None
def integrer(votes):
    blocs={}
    for origin,w,valid in votes:
        if valid and origin>=0:blocs.setdefault(origin,set()).add(w)
    return {i:next(iter(v)) for i,v in blocs.items() if len(v)==1}
def distrib(blocs):
    u=sum(blocs.values());p=proba(u)
    supporters=[[],[]]
    for k,w in blocs.items():
        v=proba(u-w)
        if v<p:supporters[1].append(k)
        if v>p:supporters[0].append(k)
    return p, [sorted(s) for s in supporters]
def aveugle(p,appuis,tirage):
    if abs(2*p-1)>.02:return int(p>=.5)
    valid=[i for i in [0,1] if len(appuis[i])>=2]
    return valid[0] if len(valid)==1 else tirage
def decide(votes,tirage,marque,engage):
    b=integrer(votes);p,s=distrib(b)
    if not b:
        return dict(p=p,appuis=s,admissible=False,zone='sans',blocs=b,
                    sorties={n:[None,None,None] for n in ('sym','max','aveugle','generale','cond0','cond10','action10')})
    gap=abs(2*p-1);tie=gap<=.02
    zone='exacte' if gap<=1e-9 else 'quasi' if tie else 'hors'
    sym=tirage if tie else int(p>=.5)
    adm=tie and marque!=None and len(s[marque])>=2
    g=marque if adm else sym
    cond=g if engage==marque and engage!=None else sym
    candidats=dict(sym=sym,max=tirage if gap<=1e-9 else int(p>=.5),aveugle=aveugle(p,s,tirage),
                    generale=g,cond0=sym,cond10=cond,action10=sym)
    return dict(p=p,appuis=s,admissible=adm,zone=zone,blocs=b,
       sorties={k:[i,publier(p,i),cond if k=='action10' else i] for k,i in candidats.items()})
