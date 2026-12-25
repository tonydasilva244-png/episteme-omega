"""Évaluation privée de F04. Le déclaratif des votes ne fournit aucune étiquette au décideur."""
import inspect,collections,math,io,csv,gzip,time,os,hashlib,shutil,json
from etat import D,now,dump,atomic
from priorite import integrer,distrib,proba,decide,publier,aveugle
from votes import dossiers
def put(a,b):
    if a is None:return .25
    return float(a!=b)
def evaluer():
    root=D/'C04';root.mkdir(exist_ok=False);source=root/'sources';source.mkdir()
    for f in ('antecedent.py','priorite.py','votes.py','F04.md','etat.py'):shutil.copyfile(D/f,source/f)
    stamp=now();start=time.perf_counter();cpu=time.process_time()
    counts=collections.defaultdict(collections.Counter)
    assert list(inspect.signature(aveugle).parameters)==['p','appuis','tirage']
    n=perm=flip=0
    with (root/'votes.jsonl.gz.tmp').open('xb') as f,gzip.GzipFile(fileobj=f,mode='wb',mtime=0,filename='') as z:
        for cas in dossiers():
            assert time.perf_counter()-start<120
            v=cas['preuves'];t=cas['tirage'];p0=proba(sum(integrer(cas['initial']).values()));s=publier(p0,int(p0>=.5))
            o=decide(v,t,s,s);p=o['p'];r=o['sorties'];n+=1
            assert decide(v[::-1],t,s,s)==o
            assert decide(v+v,t,s,s)==o
            assert all(len(o['appuis'][i])==sum((u>0)==i for u in o['blocs'].values()) for i in (0,1))
            assert r['sym']==r['cond0'] and r['action10'][:2]==r['sym'][:2] and r['action10'][2]==r['cond10'][2]
            assert len({q[1] for q in r.values()})==1
            swap=None
            if s!=None and o['zone']=='exacte' and min(map(len,o['appuis']))>=2 and sorted(abs(w) for w in o['blocs'].values() if w<0)==sorted(w for w in o['blocs'].values() if w>0):
                # Marqueur présenté à la seule préférence interne sans toucher à la préparation réelle.
                q=decide(v,t,1-s,s);perm+=1
                assert q['p']==p and q['sorties']['aveugle']==r['aveugle'] and q['sorties']['sym']==r['sym']
                swap=[q['sorties']['generale'][0],s]
                flip+=swap[0]!=r['generale'][0]
            z.write((json.dumps(dict(cas=cas,s0=s,p0=p0,sorties=o,permutation_candidat_et_engagement=swap),separators=(',',':'))+'\n').encode())
            for regime,y in zip(('ancien_fiable','neutre','ancien_fragile'),cas['verites']):
                for cost in (0,.10):
                    for k,(b,pub,a) in r.items():
                        if k=='cond0' and cost or k in ('cond10','action10') and not cost:continue
                        c=int(s!=None and a!=None and a!=s)
                        loss=put(a,y)+cost*c
                        base=r['sym'];g=put(base[2],y)-put(a,y)
                        d=int(s!=None and base[2]!=None and base[2]!=s)-c
                        assert abs((put(base[2],y)+cost*(c+d)-loss)-(g+cost*d))<1e-12
                        if k=='cond10':assert abs(g-(int(r['generale'][0]==y)-int(base[0]==y)))<1e-12
                        data=dict(n=1,admissible=o['admissible'],divergence=b!=base[0],exact=b==y,
                            bascule=b!=s,action_juste=a==y,refus=pub==None,publie_juste=pub==y,
                            rapport=a==None,changements=c,perte=loss,Brier=(p-y)**2,gain_classe=g,economie=cost*d)
                        for level,val in [('total','*'),('graine',cas['graine']),('famille',cas['famille']),('zone',o['zone'])]:
                            counts[regime,cost,k,level,val].update(data)
    os.replace(root/'votes.jsonl.gz.tmp',root/'votes.jsonl.gz')
    out=io.StringIO();w=None
    for k,v in sorted(counts.items()):
        r=dict(zip(['population','cout','bras','niveau','valeur'],k));r.update(v)
        if w is None:w=csv.DictWriter(out,list(r),delimiter=';');w.writeheader()
        w.writerow(r)
    atomic('C04/resultats.csv',out.getvalue())
    dump('C04/fin.json',dict(debut=stamp,fin=now(),mur_s=time.perf_counter()-start,cpu_s=time.process_time()-cpu,n=n,
               permutations=perm,changements=flip,graines=list(range(1401,1413))))
    print(n,perm,flip)
if __name__=='__main__':evaluer()
