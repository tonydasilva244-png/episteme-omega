"""Vérification des huit tableaux publiés à partir des fichiers de résultats."""
from pathlib import Path
import csv,re,functools
D=Path(__file__).resolve().parent
@functools.lru_cache(None)
def rows(name):
    with (D/(name if name.endswith('.csv') else name+'/resultats.csv')).open(encoding='utf8') as f:
        return list(csv.DictReader(f,delimiter=';'))
def row(code,bras,**fields):
    keys=dict(bras=bras,**fields)
    if not code.endswith('.csv'):keys.setdefault('niveau','total')
    result,=[r for r in rows(code) if all(r[k]==v for k,v in keys.items())]
    return result
def vals(r,fields):
    return [int(r[c]) for c in fields.split()]
def brier(r):return round(float(r['Brier'])/int(r['n']),4)
def check():
    if not __debug__:raise ValueError()
    tables=[]
    for block in (D/'RAPPORT.md').read_text(encoding='utf8').split('\n\n'):
        if block.startswith('|'):
            tables.append([[float(y.replace(',','.')) for x in line.strip('|').split('|')[1:] for y in re.findall(r'[+−-]?\d+(?:,\d+)?',x.replace('−','-'))] for line in block.splitlines()[2:]])
    ref=[[] for _ in range(8)]
    def r3(b,m='identite'):return row('C03',b,population='commun',mode=m)
    for b in 'E preuve systeme selectif piece unique quorum'.split():
        ref[0].append(vals(r3(b),'consult corr necessaire r_faux r_retrait r_rang resolu exact publication'))
    for m in 'identite famille micro'.split():
        r=r3('preuve',m)
        ref[1].append([brier(r),*vals(r,'publication n corrJ J r_faux r_retrait r_rang')])
    for pop in ['ancien_fiable','neutre','ancien_fragile']:
        ref[2].append([int(row('C04',b,cout='0',population=pop)['exact']) for b in ['sym','aveugle','generale']])
        ref[2][-1].append(ref[2][-1][2]-ref[2][-1][0])
    for i,letters,arms in [(3,'abcd','direct double'),(4,'abcde','direct double distinct apparie')]:
        for a in letters:
            ref[i].append([v for b in arms.split() for v in vals(row('C0'+str(i+2)+a,b,population='commun',mode='identite'),'corr r_faux')])
    for reg,arm in [('commun','direct'),('commun','majorite'),('separe','accord'),('separe','majorite'),('commun','zero'),('perime','zero')]:
        r=row('C08',arm,regime=reg,taux='0.26')
        ref[5].append([*vals(r,'corr corr_brut perte resolu exact assure'),brier(r)])
    for fam in 'stable pente courbure inconnue attestation_fausse *'.split():
        ref[6].append(vals(row('C09','condition',niveau='famille' if fam!='*' else 'total',valeur=fam),'err J disponible corr perte retrait'))
    for b in 'S0 brut avant deux condition maintien'.split():
        ref[7].append(vals(row('corrections_C09.csv',b),'corr corr_identifiable fortuites pertes retraits')+vals(row('C09',b),'exact publie'))
    assert len(tables)==len(ref)
    for i,(a,b) in enumerate(zip(tables,ref)):
        assert len(a)==len(b)
        for j,(x,y) in enumerate(zip(a,b)):
            assert x==y,(i+1,j+1,x,y)
    print(len(ref),'tableaux conformes,',sum(len(l) for t in ref for l in t),'nombres vérifiés')
if __name__=='__main__':check()
