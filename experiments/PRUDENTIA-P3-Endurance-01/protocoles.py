"""Gestion d'examens. Ne reçoit jamais de monde, identifiant ou contrefactuel."""
from math import isfinite
from decideur import sig,plan,juge,observation,eligible,check
EXAMS=['alternative','grille']
def projet(data,arm):
    if set(data)!={'d','piece'} or type(data['piece'])!=int or data['piece'] not in (0,1):raise ValueError
    d=data['d'];check(d)
    source={'quorum':'systeme','unique':'preuve','piece':'preuve','direct':'systeme','veto':'systeme','double':'systeme','distinct':'systeme','apparie':'systeme'}.get(arm,arm)
    p=plan(d,source)
    if arm in ('piece','unique'):
        b=data['piece'] if arm=='piece' else int(abs(d['frequence'])>abs(sum(d['zone'])/3))
        p.update(exam=[EXAMS[b]],voie=arm)
    if arm=='quorum':p['voie']=arm
    if arm in ('direct','veto','double','distinct','apparie'):
        p.update(voie=arm,achat=p['J'])
    return p
def conclure(data,arm,blocks,v,mode):
    d=data['d'];pl=projet(data,arm)
    if mode not in ('choix','commun','sans') or set(blocks)!=set(pl['exam']):raise ValueError
    paid=pl['achat'] if mode=='choix' else pl['J'] if mode=='commun' and arm!='S0' else False
    if paid!=(v is not None) or (paid and (type(v) not in (int,float) or not isfinite(v))):raise ValueError
    # Une statistique complète n'est transmise que si la branche est ouverte.
    full=dict(d,zone=blocks.get('alternative',[0,0,0]),frequence=blocks.get('grille',0))
    check(full)
    j=juge(full,arm,v,pl)
    if arm in ('direct','veto','double','distinct','apparie'):
        lu=j['utilise']
        accords=0 if lu is None else sum(int((u>=0)==lu) for n,u in j['exam'])
        accepte=lu is not None and (arm=='direct' or accords>=1+(arm!='veto'))
        j.update(lecture=lu,accords=accords,adopte=None)
        if not accepte:j.update(x=d['x'],utilise=None,rejet=d['q']>1.55)
    if arm=='quorum' and j['utilise'] is None and j['adopte'] is not None:
        x,y=[z[1] for z in j['exam']]
        if x*y<=0:j.update(x=d['x'],adopte=None,rejet=d['q']>1.55)
    return j
