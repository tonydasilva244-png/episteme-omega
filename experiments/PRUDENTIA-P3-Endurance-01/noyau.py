"""Fonctions pures. Les classes 0 et 1 n'identifient aucun cas."""
from math import fsum,sqrt
def garde(q,m,peak,share,zone,P,H,second,gain,theta=.95):
    # APORIA, decision.propose, prédicats et priorités seulement
    stop=m>=theta and q<=1.25 and peak<=3
    avg=sum(zone)/max(len(zone),1)
    out=peak>3 and share>=.35
    form=q>1.55 and abs(avg)>1.5 and sum(z*avg>0 for z in zone)>=2
    grid=q>1.55 and (P>12 or H>7)
    ambiguous=second>=.15 or (q<=1.55 and m<.60)
    if out:return 'robuste'
    if stop:return 'garder'
    if form:return 'alternative'
    if grid:return 'grille'
    if q>1.55:return 'confiance'
    if ambiguous:return 'achat' if gain>=.012 else 'suspendre'
    return 'confiance'
def normaliser(w):
    s=fsum(w)
    if not (0<s<float('inf')) or any(x<0 for x in w):raise ValueError('masse')
    return [x/s for x in w]
def temperer(blocs,mode):
    if mode not in ('identite','micro','famille','doux'): raise ValueError(mode)
    if any(x<0 for b in blocs for x in b):raise ValueError('masse')
    if mode=='micro':return normaliser([fsum(sqrt(x) for x in b) for b in blocs])
    m=[fsum(b) for b in blocs]
    if mode=='famille':m=list(map(sqrt,m))
    if mode=='doux':m=[x**.8 for x in m]
    return normaliser(m)
def rangs(p):
    return [1+sum(y>x+1e-12 for y in p) for x in p]
