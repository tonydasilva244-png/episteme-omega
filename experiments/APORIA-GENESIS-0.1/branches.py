"""Issues hors ligne, calculées une fois les décisions consignées. Pas de retour au décideur."""
import math
from decision import O, OPS, state0, residual, light, tick, elapsed

def voisin(index,delta=0,alt=False):
    fam,p,j=O.DESC[index]
    p+=delta
    phase=[((t/p-j/8+.5)%1)-.5 for t in O.GRID]
    sin=tuple(math.sin(2*math.pi*u) for u in phase)
    if fam=='variable':return (fam,p,j),sin,tuple(math.cos(2*math.pi*u) for u in phase)
    def dip(u):return -max(0.,min(1.,(.11-u)/.0605))
    u=tuple(dip(abs(x)) for x in phase)
    v=tuple(dip(.5-abs(x)) for x in phase)
    if alt:return (fam,p,j),u,v
    if fam=='binaire':u=tuple(x+.5*y for x,y in zip(u,v))
    return (fam,p,j),u,sin if fam=='mixte' else O.ZERO

def constrained(x,z,y,n,mu,orig):
    """Minimum sur le cône 0 ≤ a ≤ b. La covariance linéaire reste approximative."""
    coeff,r,cov=orig(x,z,y,n,mu,False)
    if 0<=coeff[2]<=coeff[1]:return coeff,r,cov
    options=[]
    for ratio in (0.,1.):
        d=[u+ratio*v for u,v in zip(x,z)]
        avg=sum(d)/n
        b=max(0.,math.sumprod(d,y)-n*mu*avg)/(math.sumprod(d,d)-n*avg**2+.05*(1+ratio))
        err=tuple(s-(mu+b*(t-avg)) for t,s in zip(d,y))
        options.append((math.sumprod(err,err)+.05*b*b*(1+ratio),(mu-b*avg,b,b*ratio),err))
    _,coeff,r=min(options)
    return coeff,r,cov

def result(info,state,scale=1):
    return dict(**light(info),pred=[[mu,sd*scale] for mu,sd,_ in
                     (O.moments(O.components(state,t)) for t in range(224,272))])
def extended(pts,ext,alt):
    # Modification temporaire des seules tables en mémoire dans l'évaluateur privé.
    bank,size,fit=O.BANK,O.SIZE,O.fit
    try:
        O.BANK=bank+tuple(ext)
        O.SIZE=size.copy()
        O.SIZE[ext[0][0][0]]+=len(ext)
        if alt:
            it=iter(range(len(O.BANK)))
            def special(x,z,y,n,mu,pos):
                if next(it)==len(bank):return constrained(x,z,y,n,mu,fit)
                return fit(x,z,y,n,mu,pos)
            O.fit=special
        inf,st=O.estimate(*zip(*pts),'M',1.55)
        res=result(inf,st)
        res['ajouts']=[(desc,row[1],row[3],wt) for (desc,_,_),row,wt in
                        zip(ext,st[2][79:],st[1][79:])]
        if alt:
            _,b,a=st[2][-1][1]
            assert 0<=a<=b
        return res
    finally:O.BANK,O.SIZE,O.fit=bank,size,fit

def offline(pts,reading,d):
    inf,st=state0(pts)
    assert light(inf)==d['S0'] and len(st[1])==79
    z=tick()
    orig=result(inf,st)
    costs={'prevision':elapsed(z)}
    outcomes={'garder':orig}
    for op in OPS:
        z=tick()
        if op=='grille':
            out=extended(pts,[voisin(d['periodic'],x) for x in (-1,-.5,.5,1)],False)
        if op=='robuste':
            mod=[[t,y-O.SIG*(r-min(2.5,max(-2.5,r)))] for (t,y),r in zip(pts,residual(st,d['idx'],pts))]
            out=result(*state0(mod))
        if op=='achat':
            assert reading[0]==d['t']
            out=result(*O.estimate(*zip(*(pts+[reading])),'M',1.55))
        if op=='alternative':
            out=extended(pts,[voisin(d['binary'],alt=True)],True)
        if op=='confiance':
            n,weights,rows=st
            w=[math.sqrt(p) for p in weights]
            denom=sum(w)
            w=[p/denom for p in w]
            pr=dict.fromkeys(O.FAMILIES,0.)
            for p,row in zip(w,rows):pr[row[0]]+=p
            fam=max(pr,key=pr.get)
            lab='inexplique' if inf['best']>1.55 else fam if pr[fam]>=.60 else 'insuffisant'
            out=result(dict(label=lab,prob=list(pr.values()),best=inf['best']),(n,w,rows),max(1,math.sqrt(inf['best'])))
        if op=='suspendre':out=dict(orig,label='insuffisant')
        costs[op]=elapsed(z)
        assert abs(sum(out['prob'])-1)<1e-10 and len(out['pred'])==48
        outcomes[op]=out
    assert len(O.BANK)==79
    return outcomes,costs

def score(out,true,hidden):
    assert len(hidden)==48
    pr=out['prob']
    known=true in O.FAMILIES
    top=O.FAMILIES[pr.index(max(pr))]
    pred=out['pred']
    ds=[abs(y-mu) for y,(mu,sd) in zip(hidden,pred)]
    return dict(label=out['label'],ok=int(out['label']==true),
        brier=sum((v-int(f==true))**2 for f,v in zip(O.FAMILIES,pr)) if known else None,
        mx=max(pr),top=int(top==true),mae=sum(ds)/48,mse=math.sumprod(ds,ds)/48,
        cover=sum(e<=1.6448536269514722*sd for e,(_,sd) in zip(ds,pred))/48,
        width=2*1.6448536269514722*sum(s for _,s in pred)/48)
