"""Lecture des sorties existantes de C07 sans appel à un décideur."""
from etat import D,dump,now
import json,gzip,hashlib,time,collections
from series7 import bilan,arms
def analyser():
    t=time.perf_counter();cpu=time.process_time();debut=now()
    h=hashlib.sha256();diff=collections.Counter();n=0;first=None;memo={}
    with gzip.open(D/'C07/lectures.jsonl.gz','rb') as f:
        for i,line in enumerate(f,1):
            h.update(line);x=json.loads(line);c=x['cas'];u=x['sorties'];y=c['verite'];oracle=any(s['pub']==y for s in u.values())
            key=(x['taux'],c['seed'],c['paire'],c['membre'])
            if x['regime']=='commun':memo[key]=(c,u,oracle)
            if x['regime']!='perime':continue
            base,b,ideal=memo.pop(key);assert c==base
            n+=1
            if oracle!=ideal and first is None:first=dict(ligne=i,verite=y,commun={a:b[a]['pub'] for a in b},perime={a:u[a]['pub'] for a in u})
            for a in arms[:-1]:
                assert u[a]==b[a]
                r1=bilan(c,u[a],u['fixe'],'perime',a,oracle)
                r2=bilan(c,b[a],b['fixe'],'commun',a,ideal)
                for k,v in r1.items():
                    if v!=r2[k]:diff[k]+=1
    assert h.hexdigest()==json.loads((D/'C07/progression.json').read_bytes())['sha'] and not memo
    out=dict(debut=debut,fin=now(),mur_s=time.perf_counter()-t,cpu_s=time.process_time()-cpu,lignes=i,
             comparaisons=n*4,differences=diff,exemple=first,sha=h.hexdigest())
    print(out);dump('diagnostic7.json',out)
if __name__=='__main__':analyser()
