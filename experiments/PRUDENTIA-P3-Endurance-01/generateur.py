"""Mondes de développement uniquement. Le décideur n'importe jamais ce module."""
from random import Random
FAMILLES=('propre','leurre','double','perime','conflit','jumeaux','faible')
def lots(seeds,size=12,regime='normal'):
    for seed in seeds:
        r=Random(seed)
        for fam in FAMILLES:
            for n in range(size):
                # Valeurs partagées. Les identifiants n'entrent jamais dans le paquet public.
                direction=r.choice([-1,1])
                x=direction*r.uniform(.09,3.8)
                q=r.uniform(.65,1.72)
                copies=r.choice([[1,1],[1,8],[6,1],[3,12],[12,3]])
                wrong={'rare':.06,'frequent':.55}.get(regime,.26)
                truth=direction*(-1 if r.random()<wrong else 1)
                flip=fam=='jumeaux' or r.random()<.30
                model_error=r.random()<(.72 if fam=='leurre' else .18)
                glint=r.random()<.28
                noise=[r.gauss(0,.65) for _ in range(4)]
                age=fam=='perime';dep=fam=='double'
                a=.20 if fam=='faible' else (0 if fam=='jumeaux' else 1.)
                rad=.35
                active=fam!='jumeaux' or r.random()<.5
                peak,share=r.uniform(1,3.4),r.uniform(.1,.45)
                bias=r.choice([-1,1]) if fam=='jumeaux' else None
                eps=r.uniform(-rad,rad)
                grid_sig=r.random()<.70
                trick=r.random()
                for member in range(2):
                    y=truth*(-1 if member and flip else 1)
                    u=bias or y
                    rival=u*(-1 if model_error else 1)
                    shape=[1.93*rival+z for z in noise[:3]]
                    freq=1.95*(u if glint else rival)+noise[3]
                    if fam=='conflit':freq=-2*rival+noise[3]*.35
                    hint=(max(abs(freq),abs(sum(shape)/3))>1.3 and grid_sig)
                    # Observation potentielle commune, bornée sous contrat nominal.
                    measured=(direction if dep or age else u)*a+eps
                    if regime=='derive' and trick<.28:measured=-u*a+eps
                    meta=dict(a=a,rayon=rad,origine='initiale' if dep else 'capteur2',
                              date=0 if age else 1,prix=1 if active else 2)
                    public=dict(x=x,q=q,pic=peak,part=share,zone=shape,frequence=freq,
                                P=13 if hint else 8,H=5,copies=copies,offre=meta)
                    yield dict(graine=seed,famille=fam,paire=n,membre=member,verite=int(y>0),
                               lecture=measured,regime=regime,dossier=public)
