from tests5 import *
from collections import Counter
import protocoles
class Pannes(unittest.TestCase):
    def test_strates(self):
        for seed in range(10,14):
            rep=None
            for view in 'ABCDE':
                items=construire(seed,'stress6'+view,20)
                costs=Counter((c['statut'],c['canal']) for c in items)
                if view=='A':
                    ref=costs;rep=[visible(c) for c in items];assert not any(c['deplace'] for c in items)
                self.assertEqual(ref,costs);self.assertEqual(rep,[visible(c) for c in items])
                for c in items:
                    if c['canal']=='inverse':assert private_j(c['dossier']) and not c['muet'] and c['famille']!='jumeaux'
                for key in ('permutation','nouveau'):
                    assert all(abs(c[key])==abs(c['blocs']['grille']) for c in items)
                a=Counter((c['famille'],c['statut'],(c['blocs']['grille']>0)==c['verite']) for c in items)
                b=Counter((c['famille'],c['statut'],(c['permutation']>0)==c['verite']) for c in items)
                self.assertEqual(a,b)
    def test_sans_troisieme_examen(self):
        cases=construire(41,'stress6D',2)
        with Tube() as w:
            for a in ('direct','veto','double','distinct','apparie'):
                plans=w.lot(a,'plan',[visible(c) for c in cases])
                assert all(len(p['exam'])==2 for p in plans)
                items=[pack(c,a,p,'commun') for c,p in zip(cases,plans)]
                res=w.lot(a,'commun',items)
                for c,x in zip(cases,res):
                    assert len(x['exam'])==2
                    if a=='distinct':assert x['exam'][1][1]==c['nouveau']
                    if a=='apparie':assert x['exam'][1][1]==c['permutation']
    def test_pas_de_fuite(self):
        cases=construire(77,'stress6B',2)
        for c in cases:
            d=visible(c)
            for tag in ('canal','inverse_initial','statut','mobile','deplace','verite','nouveau','permutation','regime','modifiable'):
                assert tag not in d and tag not in d['d']
        with Tube() as w:
            w.lot('double','plan',[dict(d,statut='juste')],neg=True)
if __name__=='__main__':unittest.main(verbosity=2)
