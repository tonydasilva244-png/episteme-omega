"""Campagne unique sous garde externe. Aucune commande réseau, aucun agent externe."""
import sys, os, time, json, hashlib, subprocess, random, secrets, traceback, gzip, platform, itertools
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from decision import O, OPS, ARMS, tick, elapsed
from branches import offline, score
from mondes import corpus, derive
from bareme import analyse, diagnostic, row, contrasts, mix

DEST=ROOT/'campagne'
SOURCES=['observateur.py','univers.py','Protocole_APORIA_P1.md','Protocole_APORIA_P2.md',
         'mondes.py','decision.py','branches.py','bareme.py','campagne.py','lancer.py','REFERENCES.md']
REF=['bcbcefa5b47eccf79669f1c4c6e0b45422439828423b579ceae04fb35879d728',
     '62aaeaf30ecc6863baae828d8ef38825d1bd0c0445f48530755e7df4f8a8413c',
     '2429654993d785b482b0d82287d3477238419e3ff76e14f287252037ffe1fa05']
def sha(b):return hashlib.sha256(b).hexdigest()
def src():return {s:sha((ROOT/s).read_bytes()) for s in SOURCES}
def encode(data):return json.dumps(data,ensure_ascii=True,allow_nan=False,separators=(',',':'),sort_keys=True).encode()
def digest(data):return sha(encode(data))
def save(name,data):
    b=encode(data)
    if name.endswith('.gz'):b=gzip.compress(b,compresslevel=3,mtime=0)
    with (DEST/name).open('xb') as f:
        f.write(b)
        f.flush()
        os.fsync(f.fileno())
    return sha(b)
def read(name):
    b=(DEST/name).read_bytes()
    return json.loads(gzip.decompress(b) if name.endswith('.gz') else b)
def duration():return time.perf_counter()-START
def guard(case=False):
    if duration()>=(1080 if case else 1170):raise TimeoutError('limite P2')
def log(kind,**fields):
    with (DEST/'journal.jsonl').open('ab') as f:
        f.write(encode(dict(s=duration(),evenement=kind,**fields))+b'\n')
        f.flush()
        os.fsync(f.fileno())
def add(*times):return [sum(t[i] for t in times) for i in (0,1)]
ZERO=[0,0]
class Worker:
    def __init__(self):
        self.p=subprocess.Popen([sys.executable,'-I','-B','-X','utf8',str(ROOT/'decision.py')],
                 stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
                 env={k:os.environ[k] for k in ('SystemRoot','WINDIR') if k in os.environ},cwd=ROOT)
    def call(self,msg,tape=None):
        guard()
        self.p.stdin.write(encode(msg)+b'\n')
        self.p.stdin.flush()
        ans,cost=json.loads(self.p.stdout.readline())
        if ans=='ERREUR':raise RuntimeError('lecteur '+cost)
        if tape is not None:tape.append([msg,ans])
        return ans,cost
    def __enter__(self):
        assert self.call(['test'])[0]==['open','socket.connect','subprocess.Popen','os.system','exec']
        return self
    def __exit__(self,typ,*args):
        global CPU
        try:
            if typ is None:
                val,_=self.call(['fin'])
                CPU+=val
                assert self.p.wait(timeout=3)==0
        finally:
            if self.p.poll() is None:self.p.kill()
            self.p.stdin.close()
            self.p.stdout.close()

def observations(c,y=None):
    if y is None:y=c['y']
    return [[t,y[t]] for t in c['obs']]
def demande(c,theta):return ['diagnostic',observations(c),c['slots'][0],theta]

def build(stage,seeds):
    guard(True)
    cases=corpus(stage,seeds)
    assert len(cases)==dict(dev=14,selection=28,final=168)[stage]
    for num,pair in enumerate(cases):
        for c in pair:
            c['pair']=num
            c['id']=stage+'-'+str(2*num+c['m']+1).zfill(3)
            for y in [c['y'],*c['witness'].values()]:
                fp=digest(observations(c,y))
                if fp in SEEN:assert c['k'] in (2,3) and SEEN[fp]==(stage,num)
                SEEN[fp]=(stage,num)
        assert (demande(pair[0],.95)==demande(pair[1],.95))==(pair[0]['k'] in (2,3))
    if stage=='final':
        assert sum(c['reg']=='transfert' for p in cases for c in p)==168
        assert len({c['params']['loi'] for p in cases for c in p if c['k']==5})==2
    footprint=save(stage+'_mondes.json.gz',cases)
    log('corpus_verifie',phase=stage,paires=len(cases),empreinte=footprint)
    return cases

def historien(w,c,tape,d):
    info,t0=w.call(['start','E','M',1.55,observations(c)],tape)
    assert d['S0']==info
    calcul=ZERO
    offre=ZERO
    achats=credits=0
    trace=[]
    for j,slots in enumerate(c['slots']):
        choice,tm=w.call(['ask',slots],tape)
        offre=add(offre,tm)
        t=choice[0]
        if t!=None:
            achats+=1
            credits+=dict(slots)[t]
            assert credits<=12
            info,tm=w.call(['value',t,c['y'][t]],tape)
            calcul=add(calcul,tm)
        trace.append([t,info['label'],credits])
        if j==0:
            s1=info
            tm1=[t0,offre,calcul]
            a1,p1=achats,credits
    pred,tm=w.call(['finish'],tape)
    return dict(info,pred=pred),[t0,offre,add(calcul,tm)],achats,credits,trace,s1,tm1,a1,p1

def pack(out,c,op,a,p,base,diag,corr):
    costs=dict(initial=base,diagnostic=diag,correction=corr,total=add(base,diag,corr))
    return dict(**score(out,c['true'],c['y'][224:]),op=op,achats=a,credits=p,cout=costs)

def evaluate(w,c,co,tape,separe):
    guard(True)
    d,tm,draw=co['d'],co['temps'],co['tirage']
    a,at,ac,ap,path,s1,tm1,ac1,ap1=historien(w,c,tape,d)
    pts=observations(c)
    reading=[d['t'],c['y'][d['t']]]
    outcomes,ops=offline(pts,reading,d)
    replay=[pts,reading,d,digest(outcomes)]
    bras={'A':pack(a,c,'ME',ac,ap,*at)}
    # La prévision A1 est produite au même état après la première offre.
    from decision import state0
    from branches import result
    z=tick()
    if ac1:
        points=pts+[[path[0][0],c['y'][path[0][0]]]]
        st=O.estimate(*zip(*points),'M',1.55)
    else:st=state0(pts)
    z=tick()
    a1=result(*st)
    tm1[2]=add(tm1[2],elapsed(z))
    assert a1['label']==s1['label'] and a1['prob']==s1['prob']
    bras['A1']=pack(a1,c,'ME1',ac1,ap1,*tm1)
    for x,op in dict(S0='garder',**d['choices']).items():
        common=tm['stop'] if x in ('E','D','Cs','Bs','F') else ZERO
        diag=add(common,tm['indices'],tm['route'],tm['offres']) if x=='E' else common
        if x=='D':diag=add(diag,draw)
        if op=='achat' and x!='E':diag=add(diag,tm['offres'])
        target=tm['cibles'] if op in ('grille','alternative') else ZERO
        
        charge=ops['prevision'] if op in ('garder','suspendre') else ZERO
        corr=add(ops.get(op,ZERO),target,charge) if op!='garder' else ZERO
        bras[x]=pack(outcomes[op],c,op,int(op=='achat'),int(op=='achat'),add(tm['S0'],charge) if op=='garder' else tm['S0'],diag,corr)
    assert set(bras)==set(ARMS)|{'S0','A1'}
    assert all(bras[x]['credits']<=1 for x in ARMS if x!='A')
    assert all((bras[x]['op']=='garder')==d['stop'] for x in ('D','E','Bs','Cs','F'))
    counter={}
    for b,y in c['witness'].items():
        counter[b]=w.call(['lecture',observations(c,y)],tape)[0]
    perts=[int(b) for b,v in counter.items() if not bras['S0']['ok'] and v['label']==c['true']]
    inv=[int(b) for b,v in counter.items() if bras['S0']['ok'] and v['label']!=c['true']]
    r={k:c[k] for k in ('id','bloc','pair','k','reg','m','i','true','ks','ref')}
    r.update({k:d[k] for k in ('flags','primary','status','stop')})
    options={op:int(outcomes[op]['label']==c['true']) for op in OPS}
    cout_ops={op:add(ops[op],tm['cibles'] if op in ('grille','alternative') else ZERO,
                     ops['prevision'] if op=='suspendre' else ZERO) for op in OPS}
    r.update(bras=bras,act=d['choices']['E'],options=options,temoins_ok=perts,inverses=inv,
             separe=separe,cout_ops=cout_ops)
    return dict(resultat=r,ME=path,final_ME=a,premier_ME=a1,temoins=counter,actions=outcomes,
                couts=ops,messages=tape,rejeu=replay)

def campagne(stage,groups,seeds,theta):
    folder=DEST/stage
    folder.mkdir()
    rows=[]
    with Worker() as w:
        for i,pair in enumerate(groups):
            guard(True)
            key=stage+'/paire_'+str(i+1).zfill(3)
            engagements=[]
            tapes=[[],[]]
            for c,tape in zip(pair,tapes):
                d,tm=w.call(demande(c,theta),tape)
                rng=random.Random(derive('D',seeds[c['bloc']],stage,c['id']))
                z=tick()
                draw='garder' if d['stop'] else rng.choice(OPS)
                tmD=elapsed(z)
                assert d['t'] in dict(c['slots'][0]) and dict(c['slots'][0])[d['t']]==1
                engagements.append(dict(id=c['id'],d=dict(d,choices=dict(d['choices'],D=draw)),temps=tm,tirage=tmD))
            if pair[0]['k'] in (2,3):assert tapes[0]==tapes[1]
            commit=save(key+'_choix.json',engagements)
            both=[]
            for c,co,tape in zip(pair,engagements,tapes):
                t=co['d']['t']
                sep=c['k']==2 and co['d']['choices']['E']=='achat' and abs(pair[0]['latent'][t]-pair[1]['latent'][t])>=2.1
                raw=evaluate(w,c,co,tape,sep)
                both.append(raw)
                rows.append(raw['resultat'])
            stored=save(key+'_issues.json.gz',both)
            log('paire',cle=key,choix=commit,issues=stored)
    return rows

def select(groups):
    counts={x:[0,0] for x in ('0.85','0.95')}
    freq=Counter()
    selection=[]
    with Worker() as w:
        for pair in groups:
            for c in pair:
                guard(True)
                v=[]
                for th in (.85,.95):
                    d,tm=w.call(demande(c,th))
                    v.append([d,tm])
                    bad=int(d['S0']['label']!=c['true'])
                    if d['stop']:
                        counts[str(th)][0]+=1
                        counts[str(th)][1]+=bad
                assert v[0][0]['S0']==v[1][0]['S0']
                if c['k'] and bad:freq[c['k']]+=1
                selection.append(dict(id=c['id'],valeurs=v))
    valid=[float(t) for t,(n,err) in counts.items() if n>=10 and err/n<=.05]
    ref=min(freq,key=lambda k:(-freq[k],k)) if freq else None
    save('selection.json.gz',selection)
    return dict(theta=min(valid) if valid else .95,echec_calage=not valid,arrets_erreurs=counts,
                frequence={str(k):n for k,n in freq.items()},ref=ref)

def replay(stage,n):
    # Copie en mémoire des seuls messages publics et calculs hors ligne autorisés.
    # Rotation des étiquettes dans la couche d'évaluation. Aucun champ de vérité n'entre dans le canal.
    queue=[]
    worlds=read(stage+'_mondes.json.gz')
    for i in range(n):
        guard()
        key=stage+'/paire_'+str(i+1).zfill(3)
        both=read(key+'_issues.json.gz')
        for raw in both:
            queue.append((raw['messages'],raw['rejeu'],raw['resultat']['true']))
    rng=random.Random(derive('masque',stage))
    labs=[x[2] for x in queue]
    rng.shuffle(labs)
    changed=sum(x[2]!=l for x,l in zip(queue,labs))
    assert changed>0
    masked=[]
    for (msgs,post,lab),other,c in zip(queue,labs,itertools.chain.from_iterable(worlds),strict=True):
        assert c['true']==lab
        c['true']=other
        assert demande(c,msgs[0][0][-1])==msgs[0][0]
        masked.append((msgs,post))
    rng.shuffle(masked)
    nb=0
    with Worker() as w:
        for tape,post in masked:
            guard(True)
            for msg,ans in tape:
                check,_=w.call(msg)
                assert digest(check)==digest(ans)
                nb+=1
            pts,reading,d,fp=post
            assert digest(offline(pts,reading,d)[0])==fp
    log('rejeu',phase=stage,etiquettes_changees=changed,cas=len(queue),messages=nb,ecarts=0)
    return dict(cas=len(queue),messages=nb,etiquettes_changees=changed,ecarts=0)

def run():
    assert sys.flags.isolated and __debug__ and sys.flags.dont_write_bytecode
    baseline=src()
    assert list(baseline.values())[:3]==REF
    reg=dict(catalogue=len(O.BANK),voisins=4,binaire=1,bras=len(ARMS),etat_et_temoin=2,seuils=2,autres=4)
    assert sum(reg.values())==100 and len(OPS)==6
    pre=dict(sources=baseline,registre=reg,python=platform.python_version(),autorisation='Arbitrage P2 conditionnel, une seule campagne',
             graines_dev=[23001],graines_selection=[23011,23012])
    save('preinscription.json',pre)
    log('preinscription',empreinte=digest(pre))
    z=duration()
    dev=build('dev',pre['graines_dev'])
    rows=campagne('dev',dev,pre['graines_dev'],.95)
    assert len(rows)==28
    verify=dict(mesures={x:row(rows,x) for x in ARMS},diagnostic=diagnostic(rows),contrastes=contrasts([rows],1))
    assert 0<=mix(rows)<=28 and verify['diagnostic']['tous']['n']==28
    assert all(set(r['options'])==set(OPS) and len(r['bras'])==10 for r in rows)
    assert all(r['bras'][x]['ok']==(r['bras']['S0']['ok'] if s['op']=='garder' else r['options'][s['op']])
               for r in rows for x,s in r['bras'].items() if x not in ('A','A1'))
    save('controle_dev.json',verify)
    rdev=replay('dev',14)
    projection=(duration()-z)*12
    log('prevol',projection_finale_s=projection)
    selection=select(build('selection',pre['graines_selection']))
    assert src()==baseline and duration()+projection*1.6+75<1080
    frozen=dict(**pre,selection=selection,controle_dev=rdev,projection_s=projection,instant_s=duration())
    gel=save('gel_P2.json',frozen)
    assert sha((DEST/'gel_P2.json').read_bytes())==gel
    log('gel_avant_tirage',sha256=gel)
    seeds=[secrets.randbits(64) for _ in range(6)]
    assert len(set(seeds+[23001,23011,23012]))==9
    save('graines.json',dict(gel=gel,final=seeds))
    log('tirage_unique',graines=seeds)
    final=build('final',seeds)
    t0=tick()
    rows=campagne('final',final,seeds,selection['theta'])
    duration_run=elapsed(t0)
    assert len(rows)==len(set(r['id'] for r in rows))==336
    save('resultats_individuels.json.gz',rows)
    t0=tick()
    rv=replay('final',168)
    duration_replay=elapsed(t0)
    t0=tick()
    report,bs,ps=analyse(rows,selection['ref'],seeds,guard)
    save('bootstrap.json.gz',bs)
    save('redistributions.json.gz',ps)
    save('mesures.json',report)
    duration_stats=elapsed(t0)
    assert baseline==src() and sha((DEST/'gel_P2.json').read_bytes())==gel
    counted=0
    for line in (DEST/'journal.jsonl').read_bytes().splitlines():
        evt=json.loads(line)
        if evt['evenement']=='paire':
            assert sha((DEST/(evt['cle']+'_choix.json')).read_bytes())==evt['choix']
            assert sha((DEST/(evt['cle']+'_issues.json.gz')).read_bytes())==evt['issues']
            counted+=1
    assert counted==182
    guard()
    log('controles_termines',paires=counted)
    save('integrite.json',dict(gel=gel,controle=rv,paires=counted,messages=rv['messages'],configurations=sum(reg.values()),
        cpu_s=(time.process_time_ns()+CPU)/1e9,ecoule_s=duration(),calcul_final_ns=duration_run,
        rejeu_ns=duration_replay,statistiques_ns=duration_stats,versions_inchangees=src()==baseline))
if __name__=='__main__':
    assert len(sys.argv)==2 and not (DEST/'preinscription.json').exists()
    START=float(sys.argv[1])
    CPU=0
    SEEN={}
    try:run()
    except Exception as exc:
        log('interruption',erreur=type(exc).__name__,pile=[(Path(x.filename).name,x.lineno) for x in traceback.extract_tb(exc.__traceback__)])
        raise
