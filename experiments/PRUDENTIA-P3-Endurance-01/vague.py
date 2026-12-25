"""Générateur complémentaire. Les germes, les familles et les lectures restent privés."""
from random import Random
from generateur import lots
def construire(seed,regime='normal',size=12):
    r=Random(seed+901782)
    records=[]
    for case in lots([seed],size,regime):
        d=case['dossier']
        if case['membre']==0:
            wiggle=[r.gauss(0,1.35) for _ in range(4)]
            bit=r.randrange(2)
        case['blocs']=dict(alternative=d['zone'],grille=d['frequence'])
        d['zone']=[x+u for x,u in zip(d['zone'],wiggle)]
        d['frequence']+=wiggle[3]
        case['piece']=bit
        records.append(case)
    if regime.startswith('stress'):
        e=Random(seed+824395)
        pairs=list(zip(records[::2],records[1::2]))
        for duo in pairs:
            # Même politique d'offre pour chaque famille. Les conflits et la provenance sont séparés.
            o=dict(a=e.choice([1.,1.,1.,1.,.2]),rayon=.35,
               origine='initiale' if e.random()<.10 else 'capteur2',
               date=int(e.random()>.1),prix=1 if e.random()<.93 else 2)
            perturb=e.uniform(-.35,.35)
            bad=e.random();silent=e.random()
            for c in duo:
                d=c['dossier'];d['offre']=o
                d['P']=13 if max(abs(d['frequence']),abs(sum(d['zone'])/3))>1.3 else 8
                c['perturb']=perturb;c['panne']=bad;c['muet']=silent<.2
        # La condition d est une attaque contrôlée à nombre de paires en panne fixé.
        def trompe(duo):
            return sum(int((2*c['verite']-1)*v<0) for c in duo for v in
                       [sum(c['blocs']['alternative'])/3,c['blocs']['grille']])
        classables=[p for p in pairs if not p[0]['muet'] and p[0]['famille']!='jumeaux']
        k=sum(int(p[0]['panne']<.25) for p in classables)
        mauvais=set(id(p) for p in sorted(classables,key=lambda p:(-trompe(p),p[0]['panne']))[:k])
        for duo in pairs:
            for c in duo:
                y=2*c['verite']-1
                if c['famille']=='jumeaux':kind='indiscernable'
                elif c['muet'] and regime!='stressA':kind='muet'
                elif regime=='stressC' and c['panne']<.25 or regime=='stressD' and id(duo) in mauvais:kind='inverse'
                else:kind='conforme'
                d=c['dossier'];o=d['offre']
                if o['origine']=='initiale' or not o['date']:kind='reprise'
                c['canal']=kind
                sens={'indiscernable':0,'muet':0,'conforme':y,'inverse':-y,'reprise':1 if d['x']>0 else -1}[kind]
                c['lecture']=sens*o['a']+c['perturb']
    if regime.startswith('stress6'):
        ajuster(records,seed,regime[-1])
    r.shuffle(records)
    return records

def ajuster(records,seed,vue):
    """Intervention privée sur la dépendance à marginales constantes."""
    from collections import defaultdict
    from decideur import publication,eligible
    rng=Random(485933+seed)
    strates=defaultdict(list);pools=defaultdict(list)
    def statut(c):
        x=publication(c['dossier']['x'],c['dossier']['q'])
        return 'refus' if x is None else 'juste' if x==c['verite'] else 'faux'
    for duo in zip(records[::2],records[1::2]):
        good=rng.random()<.80;blind=rng.choice([-1,1])
        for c in duo:
            s=blind if c['famille']=='jumeaux' else (2*c['verite']-1)*(1 if good else -1)
            c['nouveau']=s*abs(c['blocs']['grille'])
            c['permutation']=c['blocs']['grille']
            c['statut']=statut(c);c['mobile']=False;c['deplace']=False
            c['inverse_initial']=False;c['modifiable']=False;c['examen_change']=False
            if c['muet'] and c['canal']=='conforme':
                c['canal']='muet';c['lecture']=c['perturb']
        c=duo[0]
        if c['muet'] or c['famille']=='jumeaux' or not eligible(c['dossier']['offre']):continue
        key=tuple(x['statut'] for x in duo)
        strates[key].append(duo);pools[c['famille'],key].append(duo)
    for group in pools.values():
        signatures=[tuple((x['blocs']['grille']>0)==x['verite'] for x in duo) for duo in group]
        rng.shuffle(signatures)
        for duo,changes in zip(group,signatures):
            for x,correct in zip(duo,changes):
                x['modifiable']=len(set(signatures))>1
                x['permutation']=abs(x['blocs']['grille'])*(2*x['verite']-1)*(1 if correct else -1)
                x['examen_change']=x['permutation']!=x['blocs']['grille']
    def cible(duo):
        joint=tot=0
        for c in duo:
            s=2*c['verite']-1
            u=sum(c['blocs']['alternative'])*s<0
            v=c['blocs']['grille']*s<0
            w=c['nouveau']*s<0
            h=c['permutation']*s<0
            target={'A':False,'B':v,'C':w,'D':v and w,'E':h}[vue]
            joint+=int(u and target);tot+=int(u)+int(target)
        return (-joint,-tot,duo[0]['panne'])
    for group in strates.values():
        k=sum(int(d[0]['panne']<.25) for d in group)
        for index,duo in enumerate(sorted(group,key=cible)):
            for c in duo:
                was=c['panne']<.25;bad=was if vue=='A' else index<k
                c.update(mobile=0<k<len(group),deplace=bad!=was,inverse_initial=was)
                c['canal']='inverse' if bad else 'conforme'
                c['lecture']=(2*c['verite']-1)*(-1 if bad else 1)*c['dossier']['offre']['a']+c['perturb']
