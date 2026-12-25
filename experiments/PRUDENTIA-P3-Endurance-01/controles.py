import itertools as it,math,time,json
from collections import Counter
from etat import atomic,dump,now
from noyau import garde,temperer,rangs
def audit():
    out=Counter()
    for q in [1.25,math.nextafter(1.55,0),1.55,math.nextafter(1.55,2)]:
        label=repr(q)
        for m,pic,part,z,P,H,sec,gain in it.product([.59,.60,.8,.95],[3,3.01],[.349,.35],
                [[],[1.6],[1.5,1.5],[-1.6,-1.6],[1.6,1.6],[2,-2]],[12,13],[7,8],[.149,.15],[.0119,.012]):
            x=garde(q,m,pic,part,z,P,H,sec,gain)
            out[label+' '+x]+=1
            if q<=1.55 and m>=.6:assert x not in ('alternative','grille')
            if q==1.25 and m>=.95 and pic<=3:assert x=='garder'
            if pic>3 and part>=.35:assert x=='robuste'
    for z,expect in [([1.51,1.51],'alternative'),([1.5,1.5],'grille'),([8],'grille')]:
        assert garde(1.55001,.6,3,.35,z,13,7,.2,.1)==expect
    assert garde(1.55001,.6,3,.35,[],12,7,.2,.1)=='confiance'
    assert garde(1.55,.60,3,.35,[2,2],13,8,.4,.012)=='achat'
    assert garde(1.55,.60,3,.35,[2,2],13,8,.4,.0119)=='suspendre'
    return out
def grille():
    rows=[];stats=Counter()
    for i,k in it.product(range(51,100),range(2,33)):
        p=i/100; base=[[p],[(1-p)/k]*k]
        x=temperer(base,'micro');y=temperer(base,'famille')
        assert abs(x[0]-math.sqrt(p)/(math.sqrt(p)+math.sqrt(k*(1-p))))<=1e-12
        stats['inverse_micro']+=int(x[1]>x[0]+1e-12)
        stats['publie_B_micro']+=int(x[1]>=.6-1e-12)
        stats['inverse_famille']+=int(y[1]>y[0]+1e-12)
        rows.append(dict(i=i,k=k,micro=x,famille=y))
    assert len(rows)==1519 and tuple(stats.values())==(1271,1040,0),stats
    return rows,stats
def proprietes():
    n=0
    for p,r,k,mode in it.product([0,.1,.4,.5,.59999999999,.6,.60000000001,.9,1],[.01,.5,.73,1],[1,2,9],['identite','famille','doux','micro']):
        mass=[[p],[r*(1-p)]+[(1-r)*(1-p)/k]*k,[0]]
        y=temperer(mass,mode)
        assert abs(sum(y)-1)<1e-12 and y[2]==0
        assert max(abs(u-v) for u,v in zip(y,reversed(temperer([b[::-1] for b in mass[::-1]],mode))))<1e-12
        if mode!='micro':
            assert rangs(y)==rangs([p,1-p,0])
            assert abs(temperer([[p],[1-p],[0]],mode)[0]-y[0])<1e-12
        if mode=='identite' and p>=.5:assert (p>=.60)==(y[0]>=.60)
        n+=1
    try:temperer([[0],[0]],'famille')
    except ValueError:pass
    else:raise AssertionError('zéro')
    return n
if __name__=='__main__':
    start=now();t=time.perf_counter();cpu=time.process_time()
    counts=audit();rows,grid=grille();n=proprietes()
    atomic('grille.jsonl',''.join(json.dumps(a)+'\n' for a in rows))
    res=dict(debut=start,fin=now(),mur_s=time.perf_counter()-t,cpu_s=time.process_time()-cpu,verrou=counts,
        etats=sum(counts.values()),subdivisions=n,grille=grid)
    dump('C01.json',res);print(res)
