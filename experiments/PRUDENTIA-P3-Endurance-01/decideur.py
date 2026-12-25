"""Décideur pur. Aucune entrée privée. Les actions sont distinctes de leur adoption."""
from math import exp,fsum,isfinite
from noyau import garde,temperer,rangs
def sig(x):return 1/(1+exp(-x))
def candidat(x):return int(x>=0)
def publication(x,q):
    return None if q>1.55 or sig(abs(x))<.60 else candidat(x)
def check(d):
    if set(d)!=set('x q pic part zone frequence P H copies offre'.split()):raise ValueError('champs publics')
    o=d['offre']
    if set(o)!=set('a rayon origine date prix'.split()) or o['origine'] not in ('initiale','capteur2'):raise ValueError('provenance')
    if len(d['zone'])!=3 or len(d['copies'])!=2 or not all(type(x)==int and 1<=x<=100 for x in d['copies']):raise ValueError('dimensions')
    if not all(type(v) in (float,int) and isfinite(v) for v in [d[k] for k in ('x','q','pic','part','frequence','P','H')]+d['zone']+[o[k] for k in ('a','rayon','date','prix')]):raise ValueError('nombres')
def eligible(o):return o['prix']==1 and o['date']==1 and o['origine']=='capteur2' and o['a']>o['rayon']>=0
def observation(o,v):
    if v is None or not eligible(o):return None
    fits=[i for i in [0,1] if abs(v-(2*i-1)*o['a'])<=o['rayon']+1e-12]
    return fits[0] if len(fits)==1 else None
def plan(d,bras):
    check(d);x=d['x'];q=d['q'];m=sig(abs(x));o=d['offre']
    j=eligible(o);avail=o['prix']==1
    z=sum(d['zone'])/3;f=d['frequence']
    # Le gain P2 est ici représenté par une promesse publique, pas une intégrale astronomique.
    gain=.02 if j else .004
    route=garde(q,m,d['pic'],d['part'],d['zone'],d['P'],d['H'],1-m,gain)
    if bras=='libre' and route not in ('robuste','garder'):
        if abs(z)>1.5 and sum(y*z>0 for y in d['zone'])>=2:route='alternative'
        elif d['P']>12 or d['H']>7:route='grille'
    if bras in ('E','libre'):
        exam=[route] if route in ('alternative','grille') else []
        buy=avail and route=='achat'
    else:
        route=bras
        if bras=='systeme':exam=['alternative','grille'];buy=avail
        elif bras=='selectif':
            exam=(['alternative'] if abs(z)>1.2 and x*z<0 else [])+(['grille'] if x*f<0 and (d['P']>12 or abs(f)>2) else [])
            buy=j and (bool(exam) or m<.78)
        elif bras=='preuve':exam=[];buy=j
        elif bras=='sans_achat':exam=['alternative','grille'];buy=False
        elif bras=='S0':exam=[];buy=False
        else:raise ValueError('bras')
    return dict(voie=route,exam=exam,achat=buy,J=j)
def examiner(d,name):
    # Deux ajustements de développement. Une forme et une caractéristique périodique.
    if name=='alternative':return sum(d['zone'])/3
    if name=='grille':return d['frequence']
    raise ValueError(name)
def juge(d,bras,v,pl):
    x=d['x'];q=d['q'];z=x
    act=pl['voie'];exam=[(nom,examiner(d,nom)) for nom in pl['exam']]
    adopte=None;bloc=False
    if act=='robuste':z=.8*x
    if act=='suspendre':bloc=True
    if exam:
        nom,c=max(exam,key=lambda t:abs(t[1]))
        if bras in ('E','libre') or abs(c)>abs(x)+.25:
            z=c;adopte=nom
    lu=observation(d['offre'],v)
    if lu is not None:
        z=(2*lu-1)*2.65
        bloc=False
    return dict(x=z,exam=exam,adopte=adopte,utilise=lu,bloc=bloc,rejet=q>1.55 and not (adopte or lu is not None))
def sortie(d,jugement,mode):
    x=jugement['x'];p=sig(x)
    w=[[(1-p)/d['copies'][0]]*d['copies'][0],[p/d['copies'][1]]*d['copies'][1]]
    mass=temperer(w,mode)
    top=int(mass[1]>=mass[0])
    pub=None if jugement['bloc'] or jugement['rejet'] or mass[top]<.6 else top
    return dict(poids=w,masses=mass,rangs=rangs(mass),tete=top,pub=pub)
