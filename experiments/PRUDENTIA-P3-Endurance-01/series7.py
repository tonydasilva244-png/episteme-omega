"""Comparaison privée sur signaux bruts. Le canal aveugle n'a ni référence ni réponse alternative."""
from signaux import signaux,realiser
from etat import D,END,dump,now,atomic
from collections import Counter,defaultdict
import json,time,sys,gzip,csv,io,hashlib,subprocess,shutil,os,statistics
arms=['fixe','direct','accord','majorite','zero']
def req(p,arm,items):
    p.stdin.write(json.dumps([arm,items],allow_nan=False,separators=(',',':'))+'\n');p.stdin.flush()
    return json.loads(p.stdout.readline())
def paquet(c,reg,arm):
    obs=realiser(c,reg)
    if not obs or arm=='fixe':return None
    raw,zero=obs
    return [*raw[:2],zero] if arm=='zero' else raw
def bilan(c,out,old,reg,arm,oracle):
    y=c['verite'];p=out['poids'][1];pub=out['pub'];s=old['pub']
    ok=y==s;err=s!=None and not ok;correct=pub==y;j=c['entree'][1]>.35 and c['entree'][3]==1
    clean=j and not c['pannes'][0]
    proof=clean or (j and arm=='zero' and reg!='perime')
    return dict(n=1,err=err,J=err and j,justes=ok,abst=s==None,oracle=err and oracle,
      achat=out['achete'],examens=out['examen'],acquise=err and out['achete'],utilisee=err and out['utilise'],
      disponible=err and proof,corr=err and correct,corr_brut=err and correct and clean and out['utilise'],
      corr_preuve=err and correct and out['utilise'] and proof,perte=ok and pub!=None and not correct,
      retrait=ok and pub==None,rang=ok and out['tete']!=y,resolu=s==None and correct,
      mauvais=not correct and pub!=None,assure=pub!=None and not correct and max(p,1-p)>=.90,
      exact=correct,couverture=pub!=None,Brier=(p-y)**2)
def invariant(a,b):
    return {k:v for k,v in a.items() if k!='oracle'}=={k:v for k,v in b.items() if k!='oracle'}
def main():
    root=D/'C08';root.mkdir(exist_ok=False);source=root/'sources';source.mkdir()
    for f in ('series7.py','signaux.py','lecture.py','F07.md','F08.md','etat.py','tests7.py','tests8.py'):shutil.copyfile(D/f,source/f)
    tm=time.perf_counter();cpu=time.process_time();debut=now()
    seeds=list(range(1801,1813));rates=[.06,.26,.55];regimes=['commun','separe','perime']
    dump('C08/plan.json',dict(graines=seeds,taux=rates,regimes=regimes,debut=debut))
    totals=defaultdict(Counter);examples={};h=hashlib.sha256();n=0;channel=0
    p=subprocess.Popen([sys.executable,'-I','-B','-X','utf8',str(D/'lecture.py')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding='utf8')
    try:
        with (root/'lectures.jsonl.gz.tmp').open('xb') as f,gzip.GzipFile(filename='',fileobj=f,mode='wb',mtime=0,compresslevel=2) as z:
            for rate in rates:
                for seed in seeds:
                    if time.perf_counter()-tm>120 or time.time()>=END-10:raise TimeoutError
                    cases=list(signaux(seed,rate))
                    t=time.perf_counter()
                    buy=req(p,'offre',[c['entree'] for c in cases]);channel+=time.perf_counter()-t
                    for reg in regimes:
                        stats={}
                        for arm in arms:
                            ins=[[c['entree'],paquet(c,reg,arm)] for c in cases]
                            assert all((u[1]!=None)==(b and arm!='fixe') for u,b in zip(ins,buy))
                            t=time.perf_counter();stats[arm]=req(p,arm,ins);channel+=time.perf_counter()-t
                        if reg=='commun':commun=stats
                        if reg=='perime':
                            for a in arms[:-1]:assert stats[a]==commun[a]
                        for i,c in enumerate(cases):
                            n+=1;res={a:stats[a][i] for a in arms};old=res['fixe']
                            assert (old['pub']==None)==(c['statut']=='refus')
                            oracle=any(x['pub']==c['verite'] for x in res.values())
                            for arm,out in res.items():
                                row=bilan(c,out,old,reg,arm,oracle)
                                for lev,val in [('total','*'),('graine',str(seed)),('famille',c['famille'])]:
                                    totals[rate,reg,arm,lev,val].update(row)
                                for bad in ['perte','retrait','assure','mauvais']:
                                    if row[bad]:examples.setdefault(f'{rate}.{reg}.{arm}.{bad}',dict(ligne=n,mesures=paquet(c,reg,arm),verite=c['verite'],avant=old['pub'],apres=out['pub']))
                            b=(json.dumps(dict(cas=c,regime=reg,taux=rate,cibleEtExamens=realiser(c,reg),sorties=res),
                                allow_nan=False,separators=(',',':'))+'\n').encode()
                            h.update(b);z.write(b)
                    z.flush();f.flush();os.fsync(f.fileno())
                    dump('C08/progression.json',dict(taux=rate,graine=seed,lignes=n,sha=h.hexdigest(),date=now()))
    finally:
        p.stdin.close();p.stdout.close();assert p.wait(timeout=4)==0
    os.replace(root/'lectures.jsonl.gz.tmp',root/'lectures.jsonl.gz')
    out=io.StringIO();w=None
    for keys,row in sorted(totals.items()):
        r=dict(zip(['taux','regime','bras','niveau','valeur'],keys));r.update(row)
        if w is None:w=csv.DictWriter(out,list(r),delimiter=';');w.writeheader()
        w.writerow(r)
    for rate in rates:
        for reg in regimes:
            assert len({totals[rate,reg,a,'total','*']['achat'] for a in arms[1:]})==1
            assert len({totals[rate,reg,a,'total','*']['examens'] for a in arms[1:]})==1
        for arm in ['direct','accord','majorite']:
            assert invariant(totals[rate,'commun',arm,'total','*'],totals[rate,'perime',arm,'total','*'])
        for reg in regimes:assert len({totals[rate,reg,a,'total','*']['oracle'] for a in arms})==1
        assert totals[rate,'commun','accord','total','*']==totals[rate,'commun','direct','total','*']
    atomic('C08/resultats.csv',out.getvalue());dump('C08/echecs.json',examples)
    info=dict(n=n,debut=debut,fin=now(),mur_s=time.perf_counter()-tm,cpu_eval_s=time.process_time()-cpu,canal_s=channel,sha_traces=h.hexdigest())
    dump('C08/fin.json',info);print(info)
if __name__=='__main__':main()
