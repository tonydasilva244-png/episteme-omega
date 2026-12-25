"""Génération privée de signaux bruts de développement. Aucun fichier historique."""
from random import Random
from collections import defaultdict
def signaux(seed,erreur,n=40):
    r=Random(seed+17890)
    pairs=[]
    for fam in ('stable','faible','jumelle','ancienne','exploitable'):
        for index in range(n):
            x=r.choice([-1,1])*r.uniform(.12 if fam!='stable' else 1.8,3.8)
            a={'jumelle':0.,'faible':.30,'exploitable':.85}.get(fam,1.)
            pub=[x,a,.35,int(fam!='ancienne'),'second']
            first=1 if x>0 else -1
            latent=first*(-1 if r.random()<erreur else 1)
            flip=r.random()<.30
            noise=[r.uniform(-.35,.35) for _ in range(4)]
            duo=[]
            for member in [0,1]:
                y=latent*(-1 if member and (flip or fam=='jumelle') else 1)
                status='refus' if abs(x)<.4054651081081644 else ('juste' if first==y else 'faux')
                duo.append(dict(seed=seed,paire=len(pairs),famille=fam,membre=member,statut=status,
                    entree=pub,bruits=noise,verite=int(y>0),pannes=[False]*3))
            pairs.append(duo)
    groups=defaultdict(list)
    for pair in pairs:
        _,a,radius,date,_=pair[0]['entree']
        if a>radius and date==1:groups[tuple(m['statut'] for m in pair)].append(pair)
    for group in groups.values():
        for i in range(3):
            faulty=r.sample(range(len(group)),round(len(group)*.2))
            for z in faulty:
                for m in group[z]:m['pannes'][i]=True
    r.shuffle(pairs)
    for duo in pairs:
        for cas in duo:yield cas
def realiser(cas,regime):
    _,a,rayon,date,_=cas['entree']
    if not (a>rayon and date):return None
    s=a*(2*cas['verite']-1)
    panne=cas['pannes']
    offsets=[-2*s*int(panne[i if regime=='separe' else 0]) for i in range(3)]
    y=[s+offsets[i]+cas['bruits'][i] for i in range(3)]
    zero=cas['bruits'][3]+(offsets[0] if regime!='perime' else 0.)
    return y,zero
