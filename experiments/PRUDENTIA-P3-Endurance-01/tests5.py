from tests3 import *
from laboratoire import EXAMS
class Contrats(unittest.TestCase):
    def test_comparabilite(self):
        for seed in range(109,113):
            a,b,c,d=[construire(seed,'stress'+code,3) for code in 'ABCD']
            for row in zip(a,b,c,d):
                assert all(visible(u)==visible(row[0]) and row[0]['blocs']==u['blocs'] and row[0]['verite']==u['verite'] for u in row)
                if row[0]['famille']=='jumeaux':
                    assert all(u['canal'] in ('reprise','indiscernable') for u in row)
    def test_veto(self):
        c=construire(72,'stressA',1)[0]
        c['dossier'].update(x=2,q=1,offre=dict(a=1.,rayon=.35,date=1,origine='capteur2',prix=1))
        c['lecture']=-1
        with Tube() as w:
            for n in range(3):
                c['blocs']={'alternative':([-1]*3 if n>=1 else [1]*3),'grille':-1 if n>=2 else 1}
                for k,arm in enumerate(('direct','veto','double')):
                    p=w.lot(arm,'plan',[visible(c)])[0]
                    j=w.lot(arm,'commun',[pack(c,arm,p,'commun')])[0]
                    assert p['achat'] and p['exam']==EXAMS and j['accords']==n
                    self.assertEqual(j['x']<0,n>=k)
                    self.assertEqual(j['utilise'] is not None,n>=k)
    def test_conservation(self):
        a=construire(1900,'stressC',2)
        for c in a:
            d=c['dossier'];o=d['offre']
            if private_j(d):
                y=observation(o,c['lecture'])
                if c['canal']=='conforme':assert y==c['verite']
                elif c['canal']=='inverse':assert y==1-c['verite']
                else:assert y is None
if __name__=='__main__':unittest.main(verbosity=2)
