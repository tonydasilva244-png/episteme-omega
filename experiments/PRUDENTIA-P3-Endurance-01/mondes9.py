from random import Random
def produire(seed):
    r=Random(seed+88588)
    for fam in ('stable','pente','courbure','inconnue','attestation_fausse'):
        for index in range(20):
            signe=r.choice([-1,1]);s0=signe if r.random()<.70 else -signe
            a=1200;rayon=100;b=None if fam=='inconnue' else 250
            niveau=r.randint(-1900,1900)
            pente=r.choice([-1600,1600]) if fam in ('pente','courbure') else 0
            x0,x1,x2=[r.randint(-100,100) for _ in range(3)]
            courbe=r.randint(-250,250) if fam=='courbure' else 0
            espece=fam in ('inconnue','attestation_fausse')
            inverse=espece or r.random()<.4
            pair=[]
            for member in range(2):
                y=signe*(-1 if member and inverse else 1)
                rupture=2*signe*a if espece and member else courbe
                lectures=[niveau-pente+x0,niveau+y*a+rupture+x1,niveau+pente+x2]
                publique=[int(s0>0),a,rayon,b,lectures]
                pair.append(dict(graine=seed,famille=fam,index=index,membre=member,verite=int(y>0),
                    rupture=rupture,public=publique,borne_honoree=b is not None and abs(rupture)<=b))
            if espece:assert pair[0]['public']==pair[1]['public'] and pair[0]['verite']!=pair[1]['verite']
            if r.random()<.5:pair.reverse()
            yield pair
