"""Décideur isolé. Dialogue limité à des matrices de valeurs numériques et des options fixes."""
import sys, math, json, time
from math import sin, cos, pi, sqrt, log, exp, log2, erf
from operator import itemgetter
from math import sumprod as dot

SIG=.70
P=(16,24,32)
FAMILIES=('plat','transit','variable','binaire','incident','mixte')
GRID=tuple(range(272))
ZERO=(0.,)*272
S={p:tuple(sin(2*pi*t/p) for t in GRID) for p in P}
C={p:tuple(cos(2*pi*t/p) for t in GRID) for p in P}

def designs():
    yield ('plat',0,0),ZERO,ZERO
    for j in (24,48,72):
        yield ('incident',0,j),tuple(float(t>=j) for t in GRID),ZERO
    for p in P:
        yield ('variable',p,0),S[p],C[p]
        for j in range(8):
            phase=tuple(((t/p-j/8+.5)%1)-.5 for t in GRID)
            dip=tuple(-max(0.,min(1.,(.11-abs(u))/.0605)) for u in phase)
            double=tuple(x-.5*max(0.,min(1.,(.11-abs(.5-abs(u)))/.0605)) for x,u in zip(dip,phase))
            yield ('transit',p,j),dip,ZERO
            yield ('binaire',p,j),double,ZERO
            yield ('mixte',p,j),dip,tuple(sin(2*pi*u) for u in phase)
BANK=tuple(designs())
DESC=[b[0] for b in BANK]
SIZE={k:sum(z[0]==k for z in DESC) for k in FAMILIES}

def entropy(probs):
    return -sum(p*log2(p) for p in probs if p>0)

def fit(x,z,ys,n,mu,positive):
    """Deux pentes centrées au plus, ridge faible. Première pente positive pour les baisses."""
    mx,mz=sum(x)/n,sum(z)/n
    xx=dot(x,x)-n*mx*mx+.05
    zz=dot(z,z)-n*mz*mz+.05
    xz=dot(x,z)-n*mx*mz
    xt=dot(x,ys)-n*mx*mu
    zt=dot(z,ys)-n*mz*mu
    det=xx*zz-xz*xz
    b=(xt*zz-zt*xz)/det
    a=(zt*xx-xt*xz)/det
    if positive and b<0:b,a=0.,zt/zz
    pred=tuple(mu+b*(u-mx)+a*(v-mz) for u,v in zip(x,z))
    r=tuple(y-f for y,f in zip(ys,pred))
    return (mu-b*mx-a*mz,b,a),r,(mx,mz,zz/det,xx/det,-xz/det)

def views(ts):
    # Repliement sur 8 phases. Les colonnes vides ne sont pas imputées.
    take=itemgetter(*ts)
    folds=[]
    spectra=[]
    for p in P:
        bins=[[] for _ in range(8)]
        for i,t in enumerate(ts):bins[(8*t//p)%8].append(i)
        folds.append([tuple(b) for b in bins if b])
        spectra.append((take(S[p]),take(C[p])))
    return folds,spectra

def penalties(r,bins,harmonics,mode):
    phase=freq=0.
    if mode in ('P','M'):
        for parts in bins:
            tot=0.
            for ids in parts:
                s=0.
                for i in ids:s+=r[i]
                tot+=s*s/len(ids)
            phase=max(phase,tot/(SIG*SIG))
    if mode in ('H','M'):
        freq=max(dot(r,u)**2+dot(r,v)**2 for u,v in harmonics)*2/(len(r)*SIG*SIG)
    return phase,freq

def estimate(ts,ys,mode,tau):
    n=len(ts)
    mean=sum(ys)/n
    take=itemgetter(*ts)
    folds,harmonics=views(ts) if mode!='T' else ((),())
    fits=[]
    scores=[]
    for (family,p,j),u,w in BANK:
        k=1+int(u is not ZERO)+int(w is not ZERO)
        coeff,r,cov=fit(take(u),take(w),ys,n,mean,family in ('transit','mixte','binaire'))
        chi=dot(r,r)/(SIG*SIG)
        a,b=penalties(r,folds,harmonics,mode)
        # Poids relatifs heuristiques, et non probabilités physiques.
        score=(chi+k*log(n)+.40*max(0.,a-12)+.40*max(0.,b-7))/3+log(SIZE[family])
        # Le témoin sans signal doit pouvoir franchir le seuil sur une série constante.
        if family=='plat':score-=log(2.5)
        scores.append(score)
        fits.append((family,coeff,cov,chi/(n-k),a,b,[ts[i] for i,x in enumerate(r) if abs(x)>3*SIG]))
    base=min(scores)
    weights=[exp(base-q) for q in scores]
    z=sum(weights)
    weights=[w/z for w in weights]
    probs=dict.fromkeys(FAMILIES,0.)
    for (fam,*_),pr in zip(fits,weights):probs[fam]+=pr
    label=max(probs,key=probs.get)
    best=min(fitrow[3] for fitrow in fits)
    decision='inexplique' if best>tau else label if probs[label]>=.60 else 'insuffisant'
    rows=[]
    for idx,((fam,coeff,cov,red,a,b,bad),score,pr) in enumerate(zip(fits,scores,weights)):
        state='R' if red>tau else 'D' if score-base>5 else 'S' if fam==decision and pr>=.10 else 'C'
        rows.append([*map(lambda t:round(t,8),coeff),round(red,6),round(score,6),round(pr,10),
                     state,bad,round(a,5),round(b,5)])
    # Les 79 poids demeurent dans les calculs, y compris les faibles contributions.
    info=dict(label=decision,best=best,prob=list(probs.values()),entropy=entropy(probs.values()),
              h_models=entropy(weights),models=rows)
    return info, (n,weights,fits)

def components(state,t):
    n,weights,fits=state
    results=[]
    for weight,fitrow,(_,u,v) in zip(weights,fits,BANK):
        _,(a,b,c),(mx,mz,xx,zz,xz),*_=fitrow
        x,y=u[t]-mx,v[t]-mz
        sd=SIG*sqrt(1+1/n+xx*x*x+zz*y*y+2*xz*x*y)
        results.append((weight,a+b*u[t]+c*v[t],sd))
    return results

def moments(rows):
    mu=sum(p*m for p,m,_ in rows)
    between=sum(p*(m-mu)**2 for p,m,_ in rows)
    var=between+sum(p*s*s for p,_,s in rows)
    return mu,sqrt(var),between

def mutual(rows,mu,sd):
    """Information mutuelle modèle / mesure discrétisée en 5 catégories, en bits."""
    edges=(mu-1.2*sd,mu-.35*sd,mu+.35*sd,mu+1.2*sd)
    out=[0.]*5
    cond=0.
    for p,m,s in rows:
        last=0.
        for j,x in enumerate(edges):
            c=.5+.5*erf((x-m)/(sqrt(2)*s))
            w=max(0.,c-last)
            out[j]+=w*p
            if w>0:cond-=p*w*log2(w)
            last=c
        w=1-last
        out[4]+=w*p
        if w>0:cond-=p*w*log2(w)
    return max(0.,entropy(out)-cond)

def choose(method,state,ts,slots,left):
    avail=[(t,cost) for t,cost in slots if cost<=left]
    if not avail:return [None,'budget',[]]
    if method=='B':
        t=next((x for x,c in avail if x%16==8),None)
        return [t,'fixe' if t is not None else 'budget',[]]
    if method=='C':return [avail[0][0],'aleatoire',[]]
    assert method in ('D','E')
    options=[]
    for t,cost in avail:
        comp=components(state,t)
        mu,sd,var=moments(comp)
        if method=='E':
            gain=mutual(comp,mu,sd)
            recent=sum(exp(-(t-x)/3) for x in ts[-5:])
            score=gain/(cost*(1+recent))
        else:
            score=var
            gain=recent=None
        options.append([t,cost,score,mu,sd,var,gain,recent])
    best=max(options,key=lambda o:(o[2],-o[0]))
    if method=='E' and best[2]<.012:return [None,'peu_informatif',options]
    return [best[0],'divergence' if method=='D' else 'gain',options]

class Agent:
    def __init__(self):
        self.opened=False
    def receive(self,args):
        action=args[0]
        if action=='catalogue':
            assert len(args)==1
            return DESC
        if action=='start':
            _,method,mode,tau,points=args
            assert method in ('A','B','C','D','E') and mode in ('T','P','H','M') and tau in (1.55,1.95,2.4)
            assert len(points)==40 and all(type(t)==int and 0<=t<96 and type(y)==float and math.isfinite(y) for t,y in points)
            self.ts,self.ys=map(list,zip(*points))
            assert self.ts==sorted(set(self.ts))
            self.method,self.mode,self.tau=method,mode,tau
            self.left,self.j,self.pending=12,0,None
            self.opened=True
        else:
            assert self.opened
            if action=='ask':
                _,slots=args
                assert not self.pending and self.method!='A' and self.j<8
                lo=96+self.j*16
                assert len(slots)==10 and len(set(t for t,c in slots))==10
                assert all(type(t)==int and lo<=t<lo+16 and type(c)==int and c in (1,2,3) for t,c in slots)
                result=choose(self.method,self.state,self.ts,slots,self.left)
                self.j+=1
                if result[0] is not None:
                    self.pending=result[0]
                    self.left-=dict(slots)[self.pending]
                return result
            if action=='finish':
                assert len(args)==1 and self.pending is None
                self.opened=False
                return [moments(components(self.state,t))[:2] for t in range(224,272)]
            assert action=='value' and len(args)==3 and self.pending is not None and args[1]==self.pending
            assert type(args[2])==float and math.isfinite(args[2])
            self.ts.append(self.pending)
            self.ys.append(args[2])
            self.pending=None
        info,self.state=estimate(self.ts,self.ys,self.mode,self.tau)
        return info

def guard(event,args):
    if event=='open' or event.startswith(('socket.','subprocess.','os.','ctypes.','import','exec','compile')):
        raise PermissionError('opération interdite')

if __name__=='__main__':
    assert sys.flags.isolated and __debug__
    json.loads('[]')
    sys.addaudithook(guard)
    agent=Agent()
    for line in sys.stdin:
        t=time.perf_counter_ns()
        try:
            ans=agent.receive(json.loads(line))
            msg=[ans,time.perf_counter_ns()-t,time.process_time_ns()]
            print(json.dumps(msg,allow_nan=False,separators=(',',':')),flush=True)
        except Exception as exc:
            print(json.dumps([type(exc).__name__,-1]),flush=True)
            break
