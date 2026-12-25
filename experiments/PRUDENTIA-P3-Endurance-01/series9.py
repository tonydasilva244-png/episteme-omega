from mondes9 import produire
from etat import D,dump,now,atomic,END
import subprocess,sys,json,collections,gzip,hashlib,time,csv,io,os,shutil
def job():
    start=now();t=time.perf_counter();cpu=time.process_time()
    root=D/'C09';root.mkdir(exist_ok=False);source=root/'sources';source.mkdir()
    for f in ('series9.py','mondes9.py','deuxzeros.py','tests9.py','F09.md','etat.py'):shutil.copyfile(D/f,source/f)
    seeds=list(range(1901,1913));dump('C09/plan.json',dict(graines=seeds,debut=start))
    counts=collections.defaultdict(collections.Counter);errors={};h=hashlib.sha256();n=identiques=0
    p=subprocess.Popen([sys.executable,'-I','-B','-X','utf8',str(D/'deuxzeros.py')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding='utf8')
    try:
        with (root/'traces.jsonl.gz.tmp').open('xb') as f,gzip.GzipFile(fileobj=f,filename='',mode='wb',mtime=0) as z:
            for seed in seeds:
                if time.perf_counter()-t>120 or time.time()>=END-10:raise TimeoutError
                items=list(produire(seed))
                payload=[c['public'] for pair in items for c in pair]
                p.stdin.write(json.dumps(payload)+'\n');p.stdin.flush()
                results=json.loads(p.stdout.readline());assert results!='rejet' and len(results)==len(payload)
                for k,pair in enumerate(items):
                    twins=pair[0]['famille'] in ('inconnue','attestation_fausse')
                    if twins:
                        assert results[2*k]==results[2*k+1] and payload[2*k]==payload[2*k+1]
                        identiques+=1
                    for j,c in enumerate(pair):
                        n+=1;answers=results[2*k+j];y=c['verite'];s,a,r,b,v=c['public']
                        err=s!=y;ok=s==y;J=b!=None and a>2*r+b;honest=J and c['borne_honoree']
                        if honest:assert answers['condition']==answers['deux']==y
                        oracle=y in answers.values()
                        details={}
                        for arm,rep in answers.items():
                            internal=s if rep==None else rep
                            # Score conventionnel de 0,8 pour la tête. La publication est distincte.
                            p1=.8 if internal else .2
                            rec=dict(n=1,err=err,J=err and J,disponible=err and honest,oracle=err and oracle,
                              corr=err and rep==y,corrJ=err and J and rep==y,corr_preuve=err and honest and rep==y,
                              fortuit=err and rep==y and twins,justes=ok,perte=ok and rep!=None and rep!=y,
                              retrait=ok and rep==None,rang=ok and internal!=y,publie=rep!=None,exact=rep==y,
                              faux=rep!=None and rep!=y,Brier=(p1-y)**2,achat=int(arm!='S0'),examens=2*int(arm!='S0'))
                            details[arm]=dict(tete=internal,publication=rep,poids=[1-p1,p1],rangs=[1+internal,2-internal])
                            for level,val in [('total','*'),('famille',c['famille']),('graine',str(seed)),('famille_graine',c['famille']+'-'+str(seed))]:
                                counts[level,val,arm].update(rec)
                            for bad in ['perte','retrait','fortuit']:
                                if rec[bad]:errors.setdefault(arm+'.'+c['famille']+'.'+bad,dict(ligne=n,public=c['public'],verite=y,sortie=rep))
                        raw=(json.dumps(dict(cas=c,decisions=details,oracle=oracle),separators=(',',':'))+'\n').encode()
                        z.write(raw);h.update(raw)
                z.flush();f.flush();os.fsync(f.fileno())
                dump('C09/progression.json',dict(graine=seed,lignes=n,sha=h.hexdigest(),date=now()))
    finally:
        p.stdin.close();p.stdout.close();assert p.wait(timeout=4)==0
    os.replace(root/'traces.jsonl.gz.tmp',root/'traces.jsonl.gz')
    out=io.StringIO();w=None
    for keys,row in sorted(counts.items()):
        r=dict(zip(['niveau','valeur','bras'],keys));r.update(row)
        if w is None:w=csv.DictWriter(out,list(r),delimiter=';');w.writeheader()
        w.writerow(r)
        if keys[0]=='famille' and keys[1] in ('inconnue','attestation_fausse'):
            assert r['exact']==r['faux'] and r['corr']==r['perte']
    atomic('C09/resultats.csv',out.getvalue());dump('C09/echecs.json',errors)
    info=dict(debut=start,fin=now(),n=n,identiques=identiques,mur_s=time.perf_counter()-t,cpu_eval_s=time.process_time()-cpu,sha_traces=h.hexdigest())
    dump('C09/fin.json',info);print(info)
if __name__=='__main__':job()
