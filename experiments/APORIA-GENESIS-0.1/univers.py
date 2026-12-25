"""Monde artificiel inaccessible au décideur. Unités de flux en millièmes."""
import random, math, hashlib
from math import sin, pi, exp

GROUPES=('plat','transit','variable','binaire','incident','mixte','transit_decale','binaire_decale','hors_1','hors_2')
def derive(*parts):
    return int.from_bytes(hashlib.sha256(str(parts).encode()).digest()[:8],'big')

def generate(stage,seed,n):
    assert stage in ('dev','selection','final')
    # Le plan d'observation et le coût n'utilisent ni famille, ni signal.
    r=random.Random(derive(stage,seed,'planning',n))
    observed=sorted(r.sample(range(96),40))
    windows=[]
    for j in range(8):
        offsets=[8]+r.sample([i for i in range(16) if i!=8],9)
        r.shuffle(offsets) # le premier créneau abordable constitue le témoin aléatoire
        windows.append([[96+16*j+i,r.choice([1,1,2,2,3])] for i in offsets])
    return observed,windows

def eclipse(t,p,t0,width):
    u=abs((t-t0+p/2)%p-p/2)/p
    return max(0.,min(1.,(width-u)/(width*.55)))

def scene(stage,seed,index,g):
    r=random.Random(derive(stage,seed,'signal',index))
    obs,slots=generate(stage,seed,index)
    family=g.split('_')[0] if not g.startswith('hors') else 'inexplique'
    p=r.choice([16,24,32])
    t0=p*r.randrange(8)/8
    if g.endswith('decale'):p+=r.choice([-0.65,0.65])
    phase=r.random()*2*pi
    width=r.uniform(.097,.122)
    amp=r.uniform(2.4,5.4)
    variation=r.choice([-1,1])*r.uniform(1.05,2.25)
    offset=r.uniform(-1,1)
    jump=r.choice([24,48,72])
    ratio=r.uniform(.42,.60) if g!='binaire_decale' else r.uniform(.63,.78)
    direction=r.choice([1,-1])
    origin=r.randint(18,60)
    if family!='inexplique':kind=g
    elif stage=='final':kind='chirp' if g=='hors_1' else 'double_frequence'
    elif stage=='selection':kind='impulsions' if g=='hors_1' else 'rampe'
    else:kind='dent_de_scie' if g=='hors_1' else 'balayage'
    def latent(t):
        theta=2*pi*(t-t0)/p
        if family=='plat':return 0.
        if family=='variable':return .6*amp*sin(theta+phase)
        if family=='incident':return direction*amp*int(t>=jump)
        if family=='inexplique':
            if kind=='chirp':return .63*amp*sin(phase+.12*t+.0027*t*t)
            if kind=='double_frequence':return amp*(.53*sin(.37*t+phase)+.43*sin(.63*t))
            if kind=='impulsions':return amp*exp(-((t-origin)%27)/4.3)
            if kind=='rampe':return .9*amp*((t-origin)%37/18-1)
            if kind=='dent_de_scie':return amp*((t+origin)%15/15-.5)
            return amp*sin(phase+.07*t+.003*t*t)
        primary=-amp*eclipse(t,p,t0,width)
        if family=='binaire':return primary-amp*ratio*eclipse(t,p,t0+p/2,width)
        if family=='mixte':return primary+variation*sin(theta)
        return primary
    # Une seule réalisation du bruit pour tous les bras, y compris les temps non achetés.
    rn=random.Random(derive(stage,seed,'bruit',index))
    red=rn.gauss(0,.35)
    flux=[]
    for t in range(272):
        red=.6*red+rn.gauss(0,.28)
        flux.append(round(offset+latent(t)+red+rn.gauss(0,.60),7))
    secret=dict(groupe=g,classe=family,type=kind,periode=p,epoque=t0,largeur=width,
                amplitude=amp,variation=variation,phase=phase,offset=offset,saut=jump,
                ratio=ratio,signe=direction,origine=origin)
    return dict(observed=obs,slots=slots,flux=flux,truth=secret)

def corpus(stage,seed,reps):
    groups=list(GROUPES)*reps
    random.Random(derive(stage,seed,'ordre')).shuffle(groups)
    return [scene(stage,seed,i,g) for i,g in enumerate(groups)]
