"""Génération privée. Aucun import de ce module par le décideur."""
from math import sin, pi, sqrt, exp
from random import Random
from univers import derive, eclipse

def calendrier(r, regime, masque):
    p=r.choice([16,24])
    centre=r.choice([i for i in range(98,111) if i%(p//8)==0])
    phase=int(8*centre/p-4)%8
    def secondaire(t):return eclipse(t,p,centre,.11)>0
    debut=r.randint(0,84)
    possibles=[t for t in range(96) if not secondaire(t) and
               not (regime=='transfert' and debut<=t<debut+12)]
    obs=sorted(r.sample(possibles,40))
    slots=[]
    for j in range(8):
        eligibles=[t for t in range(96+16*j,112+16*j) if masque==2 or not secondaire(t)]
        fixe=centre if masque==2 and j==0 else r.choice(eligibles)
        eligibles.remove(fixe)
        w=[[fixe,1]]+[[t,r.choice([1,1,2,2,3])] for t in r.sample(eligibles,9)]
        r.shuffle(w)
        slots.append(w)
    return obs,slots,p,phase,centre,debut

def paire(stage,seed,bloc,k,i):
    tr=stage=='final' and i>=2
    reg='transfert' if tr else 'base'
    cle=(stage,seed,k,i)
    twin=k in (2,3)
    mix=k in (1,4) and i%2==1
    masque=k if twin else 2+i%2
    cases=[]
    for m in range(2):
        r=Random(derive(*cle,0 if twin else m,'monde'))
        obs,slots,p0,j0,c,gap=calendrier(r,reg,masque)
        p=r.choice([16,24,32])
        j=r.randrange(8)
        f=['plat','transit','variable','binaire','incident','mixte'][(2*i+m+2*bloc)%6]
        if k==1:f=['variable','transit','binaire','mixte'][(2*i+m+bloc)%4]
        if twin:f=['transit','binaire'][m]
        if k==4:f='binaire'
        if k==5:f='inexplique'
        if k==6:f=['plat','variable'][m]
        if twin:p,j=p0,j0
        # Garantir une phase secondaire documentée pour K4, indépendamment de tout score.
        def sec(t,ph):return eclipse(t,p,p*(ph/8+.5),.11)
        if k==4:
            j=r.choice([h for h in range(8) if sum(sec(t,h)>.5 for t in obs)>=2])
        d=r.choice([-.75,-.35,.35,.75] if tr else [-1,-.5,.5,1]) if k==1 else 0
        ratio=r.choice([.08,.96] if tr else [.15,.88]) if k==4 else .5
        a=r.uniform(4.4,5.4) if twin else (r.uniform(.7,1.3) if k==6 else r.uniform(3.2,5.4))
        angle=r.random()*2*pi
        base=r.uniform(-1,1)
        jump=r.choice([24,48,72])
        spike=r.choice(obs)
        height=r.choice([-1,1])*r.uniform(4,6) if k==6 or mix else 0
        law={'dev':'dent','selection':'pulses','final':'battement' if tr else 'pulses_amortis'}[stage] if k==5 else f
        def signal(t,skip=-1):
            u=p+(0 if skip==1 else d)
            v=.5 if skip==4 else ratio
            z=2*pi*(t/u-j/8)
            dip=-a*eclipse(t,u,u*j/8,.11)
            if f=='plat':return 0.
            if f=='transit':return dip
            if f=='variable':return .6*a*sin(z+angle)
            if f=='incident':return a*int(t>=jump)
            if f=='mixte':return dip+1.6*sin(z)
            if f=='binaire':return dip-a*v*eclipse(t,u,u*(j/8+.5),.11)
            if law=='dent':return a*((t+angle)%19/19-.5)
            if law=='pulses':return a*exp(-((t+angle)%27)/4.3)
            if law=='pulses_amortis':return a*exp(-((t+angle)%29)/7)*(.7+.3*sin(.82*t))
            return a*(.53*sin(.37*t+angle)+.43*sin(.63*t))
        rho=.83 if tr else .6
        red=r.gauss(0,.35)
        noise=[]
        for t in range(272):
            red=rho*red+r.gauss(0,.35*sqrt(1-rho*rho))
            noise.append(red+r.gauss(0,.60))
        def curve(skip=-1):
            return [round(base+signal(t,skip)+noise[t]+(height if t==spike and skip!=6 else 0),7) for t in range(272)]
        ks=[k,6] if mix else [k]
        y=curve()
        witnesses={str(b):curve(b) for b in ks if b in [1,4,6]}
        for b,w in witnesses.items():
            assert any(y[t]!=w[t] for t in obs)
            if b=='6':assert sum(u!=v for u,v in zip(y,w))==1
        assert len(set(obs))==40 and len(slots)==8 and all(len(dict(w))==10 and 1 in dict(w).values() for w in slots)
        ref='multiples' if mix else 'concurrentes' if k==2 else 'indeterminable' if k==3 else 'isolee'
        params=dict(p=p,decalage=d,j=j,rapport=ratio,amplitude=a,angle=angle,niveau=base,saut=jump,
                    anomalie=[spike,height],loi=law,rho=rho,masque=masque,centre=c,trou=gap if tr else None)
        cases.append(dict(stage=stage,bloc=bloc,k=k,i=i,m=m,reg=reg,ks=ks,ref=ref,true=f,params=params,
                          obs=obs,slots=slots,y=y,latent=[signal(t) for t in range(272)],witness=witnesses))
    if twin:
        a,b=cases
        assert a['true']!=b['true'] and a['obs']==b['obs'] and a['slots']==b['slots']
        times=a['obs']+([] if k==2 else [t for w in a['slots'] for t,cost in w])
        assert all(a['latent'][t]==b['latent'][t] and a['y'][t]==b['y'][t] for t in times)
        if k==2:assert max(abs(a['latent'][t]-b['latent'][t]) for t,cost in a['slots'][0] if cost==1)>=2.1
        assert any(a['latent'][t]!=b['latent'][t] for t in range(224,272))
    return cases

def corpus(stage,seeds):
    groups=[paire(stage,s,b,k,i) for b,s in enumerate(seeds) for k in range(7)
            for i in range(4 if stage=='final' else 2)]
    Random(derive(stage,*seeds,'ordre')).shuffle(groups)
    return groups
