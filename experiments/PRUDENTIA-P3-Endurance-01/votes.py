from random import Random
def dossiers():
    for seed in range(1401,1413):
        rng=Random(seed)
        for fam in ('symetrie','quasi','asymetrie','copies','dependance','perime','contradiction','jumeaux'):
            for pair in range(12):
                a=rng.choice([-1,1]);h=rng.choice([21,30,40,52])
                ini=[(0,a*h,True),(1,a*h,True)]
                new=[(2,-a*h,True),(3,-a*h,True)]
                if fam=='quasi':new[1]=(3,-a*h+rng.choice([-3,-2,2,3]),True)
                if fam=='asymetrie':new=[(2,-a*2*h,True),(3,-a*h,False)]
                if fam=='copies':new.extend([(3,-a*h,True)]*2)
                if fam=='dependance':new.extend([(2,-a*h,True),(2,-a*h-3,True)])
                if fam=='perime':ini=[(k,w,False) for k,w,_ in ini]
                if fam=='contradiction':new=[(2,-a*h*3,True),(3,-a*h,True)]
                tie=rng.randrange(2);u=rng.random()
                for member in range(2):
                    t=(u+.25*member)%1 if fam!='jumeaux' else float(member)
                    rates=[.80,.5,.20] if fam!='jumeaux' else [.5]*3
                    if fam in ('perime','contradiction'):rates=[.10]*3
                    yield dict(graine=seed,famille=fam,paire=pair,membre=member,initial=[(k,w,True) for k,w,_ in ini],
                               preuves=ini+new,tirage=tie,verites=[int((a>0)==(t<rate)) for rate in rates])
