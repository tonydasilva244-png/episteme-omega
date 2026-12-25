"""F10. Lectures des seules sorties. Aucune invocation de moteur ou génération."""
import time,io,csv,gzip,statistics,math,collections,json,hashlib
from etat import D,now,dump,atomic
def csvsave(f,rows):
    b=io.StringIO();w=csv.DictWriter(b,list(rows[0]),delimiter=';');w.writeheader();w.writerows(rows);atomic(f,b.getvalue())
def data(code):
    with (D/code/'resultats.csv').open(encoding='utf8') as f:return list(csv.DictReader(f,delimiter=';'))
def traces(code):
    name={'C04':'votes','C08':'lectures','C07':'lectures'}.get(code,'traces')
    h=hashlib.sha256()
    with gzip.open(D/code/(name+'.jsonl.gz'),'rb') as f:
        for i,line in enumerate(f,1):
            h.update(line);yield json.loads(line)
    if code not in ('C04','C07'):
        a=json.loads((D/code/'fin.json').read_bytes())
        assert a['n']==i and h.hexdigest()==a['sha_traces']
def summary(x,y,tag):
    a=collections.defaultdict(collections.Counter)
    for r in x:
        k=tag(r);a[k]['n']+=1
    return a
def uncertainty(code,view,label,d):
    item=dict(lot=code,vue=view,mesure=label,effets=json.dumps(d),moyenne='',bas='',haut='',sans_min='',sans_max='')
    if len(d)==12 and None not in d:
        mu=statistics.mean(d);gap=2.201*statistics.stdev(d)/math.sqrt(12)
        leave=[(sum(d)-x)/11 for x in d]
        item.update(moyenne=mu,bas=mu-gap,haut=mu+gap,sans_min=min(leave),sans_max=max(leave))
    return item
def audit():
    start=now();t=time.perf_counter();cpu=time.process_time()
    regions=[];diff=[];tracesums=[];quality=[]
    for suffix in 'abcde':
        code='C06'+suffix
        sub=collections.defaultdict(collections.Counter)
        mobile=collections.defaultdict(list)
        for i,line in enumerate(traces(code),1):
            c=line['cas'];y=c['verite']
            tag=(c['graine'],c['famille'],c['paire']);mobile[tag].append((c['mobile'],c['deplace']))
            assert (line['etats']['commun_direct']['paye']==line['engagement']['double']['J'])
            if not c['examen_change']:continue
            for arm in ('double','apparie','distinct','direct'):
                s=line['etats']['choix_S0']['sorties']['identite']['pub']
                x=line['etats']['commun_'+arm]['sorties']['identite']['pub']
                sub[arm].update(n=1,ini_faux=s!=None and s!=y,ini_justes=s==y,corr=s!=y and s!=None and x==y,perte=s==y and x!=None and x!=y,exact=x==y)
        assert all(len(v)==2 and v[0]==v[1] for v in mobile.values())
        for arm,v in sub.items():regions.append(dict(lot=code,bras=arm,**v))
    for code in ('C04','C08','C09'):
        rs=data(code);groups=collections.defaultdict(dict)
        for r in rs:
            if r['niveau']!='graine':continue
            key={'C04':(r.get('population'),r.get('cout')),'C08':(r.get('taux'),r.get('regime')),'C09':('ensemble','tous')}[code]
            groups[key][r['valeur'],r['bras']]=r
        for key,g in groups.items():
            ref={'C04':'sym','C08':'direct','C09':'avant'}[code]
            for arm in sorted(set(a for i,a in g)):
                for num,den in [('exact','n'),('Brier','n')]+([('perte','n')] if code=='C04' else [('corr','err'),('perte','justes'),('retrait','justes'),('rang','justes')]):
                    eff=[]
                    for seed in sorted(set(s for s,a in g)):
                        a=g[seed,arm];b=g[seed,ref]
                        assert a[den]==b[den]
                        eff.append((float(a[num])-float(b[num]))/float(a[den]) if float(a[den]) else None)
                    diff.append(uncertainty(code,'/'.join(key),arm+'-'+ref+' '+num,eff))
    sep=collections.defaultdict(collections.Counter)
    for rec in traces('C09'):
        c=rec['cas'];s=c['public'][0];y=c['verite'];a=c['public'][1];b=c['public'][3]
        err=y!=s;ok=not err
        identified=c['famille'] in ('stable','pente','courbure')
        J=b!=None and a>2*c['public'][2]+b
        for arm,q in rec['decisions'].items():
            pub=q['publication'];gain=err and pub==y
            sep[arm].update(n=1,erreurs=err,justes=ok,
              J=err and J,contractuel=err and c['borne_honoree'],identifiable=err and identified,corr=gain,
              corr_identifiable=gain and identified,fortuites=gain and not identified,
              pertes=ok and pub!=None and pub!=y,retraits=ok and pub==None,
              pertes_identifiables=ok and pub!=None and pub!=y and identified,
              retraits_identifiables=ok and pub==None and identified)
    for arm,a in sep.items():
        assert a['corr']==a['corr_identifiable']+a['fortuites']
        tracesums.append(dict(bras=arm,**a))
    for code in ['C02','C03',*['C05'+s for s in 'abcd'],*['C06'+s for s in 'abcde'],'C08','C09']:
        rs=data(code)
        for r in rs:
            if r['niveau']!='total':continue
            def col(k):return int(r[k])
            j=col('justes')
            a,b,c=[col(x) for x in (('perte','retrait','rang') if code in ('C08','C09') else ('r_faux','r_retrait','r_rang'))]
            if code not in ('C08','C09'):
                assert col('err')==col('corr')+col('e_retire')+col('e_faux')
                assert col('publication')==col('exact')+col('erreur')
            assert j>0
            quality.append(dict(lot=code,flux=r.get('population',r.get('regime','ensemble')),taux=r.get('taux',''),
                  bras=r['bras'],mode=r.get('mode','propre'),n=col('n'),justes=j,faux=a,retraits=b,rangs=c,
                  sous_2_5_3=int(100*a<=2*j and 100*b<=5*j and 100*c<=3*j),
                  couverture=col('publication' if 'publication' in r else ('couverture' if code=='C08' else 'publie'))/col('n'),
                  brier=float(r['Brier'])/col('n'),reussite=col('exact')/col('n')))
    # Différence de différences sur cas et bras strictement appariés.
    cross=[]
    for code in ('C03','C05a','C05b','C05c','C05d'):
        seedrows={(r['valeur'],r['bras'],r['mode']):r for r in data(code) if r['niveau']=='graine' and r['population']=='commun'}
        ref='preuve' if code=='C03' else 'direct'
        for arm in (['selectif','systeme','unique','piece','E','libre'] if code=='C03' else ['veto','double']):
            for mode in ('micro','famille','doux'):
                for measure,den in [('exact','n'),('r_faux','justes'),('r_retrait','justes'),('publication','n'),('Brier','n')]:
                    d=[]
                    for s in sorted(set(k[0] for k in seedrows)):
                        def rate(a,m):
                            x=seedrows[s,a,m];return float(x[measure])/float(x[den])
                        d.append((rate(arm,mode)-rate(arm,'identite'))-(rate(ref,mode)-rate(ref,'identite')))
                    cross.append(uncertainty(code,arm+'-'+ref+' '+mode,measure,d))
    csvsave('sous_groupe_permute.csv',regions)
    csvsave('incertitude.csv',diff);csvsave('interactions.csv',cross)
    csvsave('corrections_C09.csv',tracesums);csvsave('garde_fous.csv',quality)
    info=dict(debut=start,fin=now(),mur_s=time.perf_counter()-t,cpu_s=time.process_time()-cpu,verifications=len(quality),interactions=len(cross))
    dump('temps_bilan.json',info);print(info)
if __name__=='__main__':audit()
