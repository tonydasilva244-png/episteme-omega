"""Référence privée, couplage des bras et ventilation. N'importe aucun moteur historique."""
from pathlib import Path
import subprocess,sys,json,math,gzip,csv,io,os,time,hashlib,statistics,collections,shutil
from etat import D,END,atomic,dump,now
from generateur import lots
from decideur import sig,publication,candidat
COUNT=collections.Counter
BASE=['S0','E','libre','systeme','selectif','preuve','sans_achat']
MODES=['identite','micro','famille','doux']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def enc(v):return json.dumps(v,separators=(',',':'),ensure_ascii=False,allow_nan=False)
class Canal:
    def __init__(self):
        self.p=subprocess.Popen([sys.executable,'-I','-B','-X','utf8',str(D/'worker.py')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding='utf8')
        self.cpu=COUNT();self.calls=0;self.attente=0
    def ask(self,d,arm,phase,v=None,neg=False):
        t=time.perf_counter()
        self.p.stdin.write(enc([d,arm,phase,v])+'\n');self.p.stdin.flush()
        out,cpu=json.loads(self.p.stdout.readline())
        self.attente+=time.perf_counter()-t
        if bool(out.get('refus',False))!=neg:raise AssertionError((arm,phase,out))
        self.cpu[(arm,phase)]+=cpu;self.calls+=1
        return out
    def __enter__(self):return self
    def __exit__(self,*args):
        self.p.stdin.close();self.p.stdout.close()
        if self.p.wait(timeout=5):raise RuntimeError('décideur')
def private_j(d):
    o=d['offre']
    return o['date']==1 and o['origine']=='capteur2' and o['prix']==1 and o['a']-o['rayon']>0
def counters(case,arm,pl,pair,mode,missing,v,oracle):
    d=case['dossier'];t=case['verite'];x=d['x'];s=publication(x,d['q'])
    a=pair['sorties'][mode];j=pair['jugement'];p=a['pub'];h=a['tete']
    err=s!=None and s!=t;ok=s==t;res=p==t
    use=j['utilise'] is not None
    just=private_j(d);assert just==pl['J']
    available=d['offre']['prix']==1
    truthread=(case['lecture']-(2*t-1)*d['offre']['a'])
    discr=just and abs(truthread)<=d['offre']['rayon']+1e-12 and case.get('canal','conforme')=='conforme'
    before=missing['sorties'][mode]['pub']
    direct=err and res and discr and use and before!=t
    count=dict(n=1,err=err,justes=ok,ref0=s==None,oracle=err and oracle,
         J=err and just,possible=err and discr,offre=err and available,achetee=err and v is not None,
         acquiseJ=err and just and v!=None,utiliseeJ=err and just and use,
         preuve_vraie=err and discr and use,corr=err and res,corrJ=err and just and res,
         apres=err and res and discr and use,necessaire=direct,
         e_retire=err and p==None,e_faux=err and p!=None and not res,e_autre=err and p!=None and not res and p!=s,
         r_faux=ok and p!=None and not res,r_retrait=ok and p==None,r_rang=ok and h!=t,
         resolu=s==None and res,ref_faux=s==None and p!=None and not res,
         exact=res,erreur=p!=None and not res,interne=h==t,publication=p!=None,
         Brier=(a['masses'][1]-t)**2,achat=v!=None,consult=len(j['exam']),adoption=j['adopte']!=None,
         piege=j['adopte']!=None and candidat(dict(j['exam'])[j['adopte']])!=t,
         ignore=just and v==None,examen=bool(j['exam']),mauvaise_preuve=use and not discr,
         muette=v is not None and j.get('lecture',j['utilise']) is None,
         veto=v is not None and j.get('lecture') is not None and not use,
         perte_achat=before==t and not res, gain_achat=before!=t and res,
         faux_achat=before==t and p is not None and p!=t, retrait_achat=before==t and p is None)
    assert count['err']==count['corr']+count['e_retire']+count['e_faux']
    assert count['n']==count['exact']+count['erreur']+int(p==None)
    assert not direct or just
    return {k:int(val) if isinstance(val,bool) else val for k,val in count.items()}
def oracle_local(d,v,t):
    # Extension bornée explicite, sans accès par le processus de décision.
    z=[d['x'],sum(d['zone'])/3,d['frequence']]
    labels=[publication(w,d['q'] if i==0 else 0) for i,w in enumerate(z)]
    o=d['offre']
    if private_j(d):
        labels.append(next((i for i in [0,1] if abs((2*i-1)*o['a']-v)<=o['rayon']+1e-12),None))
    return labels,t in labels
def summarise(groups):
    output=io.StringIO();writer=None
    for key,row in sorted(groups.items()):
        r=dict(zip(['population','bras','mode','niveau','valeur'],key));r.update(row)
        if writer is None:
            writer=csv.DictWriter(output,list(r),delimiter=';');writer.writeheader()
        writer.writerow(r)
    return output.getvalue()
def contrast(groups,arms,modes):
    lines=[]
    for phase in ('choix','commun'):
        for arm in arms:
            for m in modes:
                ref='E' if phase=='choix' else 'preuve'
                if arm=='S0' and phase=='commun':continue
                seeds=sorted(k[4] for k in groups if k[:4]==(phase,arm,m,'graine'))
                for num,den in [('necessaire','J'),('corr','err'),('r_faux','justes'),('r_retrait','justes'),('exact','n'),('achat','n'),('Brier','n')]:
                    vals=[]
                    for s in seeds:
                        a=groups[phase,arm,m,'graine',s];b=groups[phase,ref,'identite','graine',s]
                        assert a[den]==b[den]
                        if a[den]==0:break
                        vals.append((a[num]-b[num])/a[den])
                    q=dict(population=phase,bras=arm,mode=m,ref=ref,mesure=num,graines=seeds)
                    if len(vals)!=len(seeds) or len(vals)<2:q.update(verdict='indéterminé')
                    else:
                        mu=statistics.mean(vals);s=statistics.stdev(vals)/math.sqrt(len(vals))
                        leave=[(sum(vals)-v)/(len(vals)-1) for v in vals]
                        q.update(effets=vals,moyenne=mu,se=s,retrait=[min(leave),max(leave)],intervalle_descriptif_95=[mu-2.201*s,mu+2.201*s] if len(vals)==12 else None)
                    lines.append(q)
    return lines
def serie(code,seeds,regime='normal',arms=BASE,modes=MODES):
    root=D/code;root.mkdir(exist_ok=False);source=root/'sources';source.mkdir()
    t=time.perf_counter();cpu=time.process_time();start=now()
    fiche=D/('F'+code[1:]+'.md')
    for f in [*D.glob('*.py'),fiche]:shutil.copyfile(f,source/f.name)
    config=dict(code=code,graines=list(seeds),regime=regime,bras=arms,modes=modes,debut=start,
                sources={p.name:sha(p) for p in source.iterdir()})
    dump(code+'/plan.json',config)
    groups=collections.defaultdict(COUNT);examples={}
    cpt=0;digest=hashlib.sha256()
    with Canal() as w,(root/'traces.jsonl.gz.tmp').open('xb') as raw,gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0,compresslevel=2) as z:
        for cas in lots(config['graines'],regime=regime):
            if time.perf_counter()-t>120 or time.time()>=END-2:raise TimeoutError
            cpt+=1;d=cas['dossier'];truth=cas['verite'];v=cas['lecture']
            # Seules les métadonnées publiques sont visibles au moment du choix.
            plans={arm:w.ask(d,arm,'plan') for arm in arms}
            oracle,can=oracle_local(d,v,truth)
            trace=dict(cas=cas,engagement=plans,oracle=oracle,etats={},affectation={})
            for arm,pl in plans.items():
                sans=w.ask(d,arm,'retrait')
                avec=None
                if pl['achat'] or (pl['J'] and arm!='S0'):
                    avec=w.ask(d,arm,'choix' if pl['achat'] else 'commun',v)
                trace['etats'][arm]=dict(sans=sans,avec=avec)
                for phase in ['choix','commun']:
                    if phase=='commun' and arm=='S0':continue
                    paid=pl['achat'] if phase=='choix' else pl['J']
                    state=avec if paid else sans
                    trace['affectation'][phase+'_'+arm]=paid
                    for mode in modes:
                        if arm=='S0' and mode!='identite':continue
                        data=counters(cas,arm,pl,state,mode,sans,v if paid else None,can)
                        for level,val in [('total','*'),('famille',cas['famille']),('graine',str(cas['graine']))]:
                            groups[phase,arm,mode,level,val].update(data)
                        for typ in ['r_faux','r_retrait','r_rang','e_faux','e_retire','ref_faux','piege','ignore','mauvaise_preuve']:
                            key='.'.join([phase,arm,mode,typ])
                            if data[typ] and key not in examples:
                                examples[key]=dict(ligne=cpt,verite=truth,s0=publication(d['x'],d['q']),interne=state['sorties'][mode]['tete'],
                                    publication=state['sorties'][mode]['pub'],acquis=paid,voie=pl['voie'])
            by=(enc(trace)+'\n').encode();z.write(by);digest.update(by)
        clock={a+'_'+ph:v for (a,ph),v in w.cpu.items()}
    os.replace(root/'traces.jsonl.gz.tmp',root/'traces.jsonl.gz')
    assert all(sha(source/f)==h==sha(D/f) for f,h in config['sources'].items())
    assert len(set(groups['commun',arm,'identite','total','*']['achat'] for arm in arms if arm!='S0'))==1
    atomic(code+'/resultats.csv',summarise(groups))
    dump(code+'/contrastes.json',contrast(groups,arms,modes))
    dump(code+'/echecs.json',examples)
    info=dict(n=cpt,debut=start,fin=now(),mur_s=time.perf_counter()-t,cpu_eval_s=time.process_time()-cpu,
        appels_locaux=w.calls,canal_s=w.attente,cpu_decisions_ns=clock,sha_traces=digest.hexdigest(),archives={f.name:sha(f) for f in root.iterdir() if f.is_file()})
    dump(code+'/fin.json',info)
    print(code,info['n'],round(info['mur_s'],3),digest.hexdigest())
if __name__=='__main__':serie('C02',range(1201,1213))
