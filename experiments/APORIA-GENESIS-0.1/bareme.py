"""Barème P2. Le témoin idéal et les réaffectations n'existent qu'ici."""
import math, random, statistics, itertools
from collections import Counter, defaultdict
from decision import OPS, ARMS
from univers import derive

ORDER=('S0',)+ARMS+('A1',)
def mean(xs):
    a=list(xs)
    return sum(a)/len(a) if a else None
def ratio(a,b):return a/b if b else None
def quant(v,p):
    a=sorted(v)
    return a[math.ceil(p*len(a))-1]
def ok(r,x='E'):return r['bras'][x]['ok']
def change(r):return not r['stop']
def err(r):return r['k']!=0 and not ok(r,'S0')
def correct(r):return int(r['flags']==r['ks'])
def match(r):return int(correct(r) and r['status']==r['ref'])
def ideal(r):return max(r['options'].values())
def possible(r):return not ok(r,'S0') and ideal(r)
def first(r):return r['primary']==r['k']
def row(rs,x):
    n=len(rs)
    ss=[r['bras'][x] for r in rs]
    good=sum(s['ok'] for s in ss)
    fixed=sum(ok(r,x) and not ok(r,'S0') for r in rs)
    worse=sum(not ok(r,x) and ok(r,'S0') for r in rs)
    start=sum(ok(r,'S0') for r in rs)
    assert good-start==fixed-worse
    known=[s for s in ss if s['brier'] is not None]
    bins=[[] for _ in range(10)]
    for s in known:bins[min(9,int(10*s['mx']))].append(s)
    ece=ratio(sum(abs(sum(s['mx']-s['top'] for s in b)) for b in bins),len(known))
    flat=[r for r in rs if r['true']=='plat']
    u=[r for r in rs if r['k']==5]
    alerts=[r for r in rs if r['bras'][x]['label']=='inexplique']
    tp=sum(ok(r,x) for r in u)
    sus=[r for r in rs if r['bras'][x]['label']=='insuffisant']
    k3=[r for r in rs if r['k']==3]
    latency=[s['cout']['total'][0]/1e6 for s in ss]
    cout={h:[sum(s['cout'][h][j] for s in ss)/1e6 for j in (0,1)] for h in ss[0]['cout']}
    return dict(n=n,justes=good,exact=good/n,corr=fixed,reg=worse,stables_ok=start-worse,
        stables_ko=n-start-fixed,reg_abst=sum(ok(r,'S0') for r in sus),
        hors_K3=mean(ok(r,x) for r in rs if r['k']!=3),
        prudent=mean(int(r['bras'][x]['label']=='insuffisant') if r['k']==3 else ok(r,x) for r in rs),
        refus=len(sus),refus_K3=sum(r['k']==3 for r in sus),n_K3=len(k3),
        annonces=len(alerts),rejets_connus=len(alerts)-tp,tp=tp,n_inconnus=len(u),
        precision=ratio(tp,len(alerts)),rappel=ratio(tp,len(u)),
        fausses_alertes=sum(r['bras'][x]['label'] not in ('plat','insuffisant') for r in flat),
        n_plat=len(flat),brier=mean(s['brier'] for s in known),ece=ece,
        bins=[[len(b),mean(s['mx'] for s in b),mean(s['top'] for s in b)] for b in bins],
        couverture=mean(s['cover'] for s in ss),largeur=mean(s['width'] for s in ss),
        mae=mean(s['mae'] for s in ss),rmse=math.sqrt(mean(s['mse'] for s in ss)),
        cout_ms=cout,mediane_ms=statistics.median(latency),p95_ms=quant(latency,.95),
        achats=sum(s['achats'] for s in ss),credits=sum(s['credits'] for s in ss),
        arrets=sum(s['op']=='garder' for s in ss),actions=dict(Counter(s['op'] for s in ss)))

def diagnostic(rs):
    e=[r for r in rs if err(r)]
    a=[r for r in rs if possible(r)]
    t=[r for r in rs if r['temoins_ok']]
    isol=[r for r in t if r['ref']=='isolee']
    def det(q):
        return dict(n=len(q),exact=sum(map(correct,q)),complet=sum(map(match,q)),principal=sum(map(first,q)),
                    inclus=sum(set(r['ks'])<=set(r['flags']) for r in q),
                    etat=sum(r['ref']==r['status'] for r in q),taux=mean(map(correct,q)),
                    nb_moyen=mean(len(r['flags']) for r in q))
    return dict(tous=det(rs),echecs=det(e),attribues=det(t),isoles=det(isol),
        faux_uniques=sum(r['k'] in (2,3) and r['status']=='isolee' for r in rs),
        etats={ref:det([r for r in rs if r['ref']==ref]) for ref in ('isolee','multiples','concurrentes','indeterminable')},
        matrice=[[sum(r['k']==k and r['primary']==a for r in rs) for a in list(range(7))+[None]] for k in range(7)],
        cooccurrences=Counter(str(r['flags']) for r in rs),
        corrigeables=len(a),resolus=sum(ok(r) for r in a),sans_remede=sum(not ok(r,'S0') and not ideal(r) for r in rs),
        diagnostic_juste_sans_gain=sum(not ok(r,'S0') and correct(r) and not ok(r) for r in rs),
        gain_diagnostic_errone=sum(not ok(r,'S0') and not correct(r) and ok(r) for r in rs),
        temoins={str(k):dict(n=sum(k in r['ks'] for r in rs),positifs=sum(k in r['temoins_ok'] for r in rs),
                   inverses=sum(k in r['inverses'] for r in rs)) for k in (1,4,6)},
        suspension_K3=sum(r['k']==3 and r['act']=='suspendre' for r in rs),
        achat_K2=sum(r['k']==2 and r['act']=='achat' for r in rs),
        utile_K2=sum(r['k']==2 and r['separe'] for r in rs),
        K3_affirmations=sum(r['k']==3 and r['bras']['E']['label']!='insuffisant' for r in rs),
        ideal_six=sum(map(ideal,rs)),ideal_avec_arret=sum(max(ok(r,'S0'),ideal(r)) for r in rs),
        plafond_actifs=sum(ideal(r) if change(r) else ok(r,'S0') for r in rs))

def mix(block):
    active=[r for r in block if change(r)]
    freq=Counter(r['act'] for r in active)
    stable=sum(ok(r,'S0') for r in block if not change(r))
    m=sum(n*sum(r['options'][a] for r in active) for a,n in freq.items())
    return stable+(m/len(active) if active else 0)

def contrasts(blocks,ref):
    rs=list(itertools.chain.from_iterable(blocks))
    e=[r for r in rs if err(r)]
    gain=sum(ok(r) for r in rs)
    return dict(Cs=(gain-sum(ok(r,'Cs') for r in rs))/len(rs),
                repartition=(gain-sum(map(mix,blocks)))/len(rs),
                diagnostic=mean(correct(r)-int([ref]==r['ks']) for r in e) if ref is not None else None,
                dominant=mean(int(first(r))-int(ref==r['k']) for r in e) if ref is not None else None,
                corrigeables=mean(ok(r) for r in rs if possible(r)),
                K2=mean(match(r) for r in rs if r['k']==2),
                K3=mean(r['act']=='suspendre' for r in rs if r['k']==3),
                isoles=mean(correct(r) for r in rs if r['ref']=='isolee' and r['temoins_ok']),
                fin= gain/len(rs))

def shuffle(blocks,seeds,guard):
    rng=random.Random(derive('redistribution',*seeds))
    data=[]
    for b in blocks:
        active=[r for r in b if change(r)]
        stable=sum(ok(r,'S0') for r in b if not change(r))
        freq=Counter(r['act'] for r in active)
        data.append((active,stable,freq))
    samples=[]
    for i in range(2000):
        if i%50==0:guard()
        successes=[]
        for active,stable,freq in data:
            ops=[r['act'] for r in active]
            rng.shuffle(ops)
            assert Counter(ops)==freq
            successes.append(stable+sum(r['options'][a] for r,a in zip(active,ops)))
        samples.append(successes)
    results=[sum(s) for s in samples]
    emp=sum(ok(r) for b in blocks for r in b)
    return dict(moyenne=mean(results),theorique=sum(map(mix,blocks)),
                bornes=[quant(results,.025),quant(results,.975)],maximum=max(results),
                queue=(1+sum(s>=emp for s in results))/2001,actifs=[dict(f) for a,s,f in data],
                cout_moyen_ms=[sum(sum(r['bras']['E']['cout']['total'][j]-r['bras']['E']['cout']['correction'][j] for r in b)+
                    (sum(n*sum(r['cout_ops'][op][j] for r in active) for op,n in freq.items())/len(active) if active else 0)
                    for b,(active,stable,freq) in zip(blocks,data))/1e6 for j in (0,1)]),samples

def analyse(rs,ref,seeds,guard):
    assert len(rs)==336
    blocks=[[r for r in rs if r['bloc']==b] for b in range(6)]
    strata=[]
    for b in blocks:
        part=defaultdict(list)
        for r in b:part[r['k'],r['reg'],r['i']].append(r)
        strata.append([])
        for k in range(7):
            for reg in ('base','transfert'):
                pairs=[v for (u,s,i),v in part.items() if u==k and s==reg]
                assert len(pairs)==2 and all(len(p)==2 for p in pairs)
                strata[-1].append(pairs)
    observed=contrasts(blocks,ref)
    par_bloc=[contrasts([b],ref) for b in blocks]
    perm,tirages=shuffle(blocks,seeds,guard)
    rng=random.Random(derive('bootstrap',*seeds))
    reps=[]
    for i in range(5000):
        if i%50==0:guard()
        boot=[[r for pair in b for _ in range(2) for r in rng.choice(pair)] for b in strata]
        reps.append(contrasts(boot,ref))
    intervals={}
    for key,v in observed.items():
        scores=[rep[key] for rep in reps]
        intervals[key]=[quant(scores,.025),quant(scores,.975)] if v!=None and None not in scores else None
    def passes(key):
        return intervals[key]!=None and intervals[key][0]>0
    def positive(key):return sum(x[key]>0 for x in par_bloc)>=4 and passes(key)
    panels={'total':rs}
    for key in ('bloc','k','reg','true'):
        for val in sorted(set(r[key] for r in rs)):
            panels[key+'_'+str(val)]=[r for r in rs if r[key]==val]
    tables={key:{x:row(v,x) for x in ORDER} for key,v in panels.items()}
    diag={key:diagnostic(v) for key,v in panels.items()}
    paired={key:{x+'-'+y:[sum(ok(r,x)>ok(r,y) for r in v),sum(ok(r,x)<ok(r,y) for r in v)]
                  for x,y in itertools.combinations(ORDER,2)} for key,v in panels.items()}
    d=diag['total']
    d['macro']=mean(diag['k_'+str(k)]['tous']['taux'] for k in range(7))
    d['macro_erreurs']=mean(t['echecs']['taux'] for k in range(1,7)
                          if (t:=diag['k_'+str(k)])['echecs']['n'])
    m=tables['total']
    E,S=m['E'],m['Cs']
    def conserve(key):
        return None not in (E[key],S[key]) and E[key]>=S[key]-.05
    # Critères conjonctifs P2. Pas de remplacement d'une mesure manquante.
    testsA=dict(cause_principale=passes('dominant'),ensemble_exact=passes('diagnostic'),
        isolation=observed['isoles']!=None and observed['isoles']>=.5,
        ambiguite=observed['K2']>=.5,prudence=observed['K3']>=.5,
        temoins=d['attribues']['n']>=20 and all(t['positifs']>0 for t in d['temoins'].values()))
    testsB=dict(avantage=positive('repartition'),queue=perm['queue']<=.025)
    testsC=dict(avantage=positive('Cs'),bat_C=E['justes']>m['C']['justes'],atteint_F=E['justes']>=m['F']['justes'],
        transfert=tables['reg_transfert']['E']['justes']>=tables['reg_transfert']['Cs']['justes'],
        alertes=E['fausses_alertes']<=S['fausses_alertes'],precision=conserve('precision'),rappel=conserve('rappel'),
        calibration=abs(E['couverture']-.9)<=abs(S['couverture']-.9)+.03,
        credits=E['credits']<=S['credits'],temps=0<S['cout_ms']['total'][0] and E['cout_ms']['total'][0]<=1.25*S['cout_ms']['total'][0],
        cpu=0<S['cout_ms']['total'][1] and E['cout_ms']['total'][1]<=1.25*S['cout_ms']['total'][1])
    tests=dict(A=testsA,B=testsB,C=testsC)
    return dict(observe=observed,blocs=par_bloc,ic95=intervals,redistribution=perm,tables=tables,
        diagnostic=diag,apparies=paired,criteres=tests,verdicts={k:all(v.values()) for k,v in tests.items()}),reps,tirages
