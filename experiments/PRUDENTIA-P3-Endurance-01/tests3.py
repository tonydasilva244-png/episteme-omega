from tests import *
from laboratoire import Tube,construire,pack,visible
class Etanche(unittest.TestCase):
    def test_isolation(self):
        c=construire(91,size=1)[0]
        d=visible(c)
        with Tube() as w:
            p=w.lot('unique','plan',[d])[0]
            h=copy.deepcopy(c);h['blocs']={'alternative':[99,99,99],'grille':-88}
            h.update(verite=4,lecture=42,paire=99)
            self.assertEqual(p,w.lot('unique','plan',[visible(h)])[0])
            for leak in ('famille','verite','blocs','oracle','graine','paire','regime','lecture'):
                w.lot('unique','plan',[dict(d,**{leak:False})],neg=True)
            a=pack(c,'unique',p,'sans')
            w.lot('unique','sans',[a])
            w.lot('unique','sans',[[d,c['blocs'],None]],neg=True)
            w.lot('unique','sans',[[d,a[1],1]],neg=True)
            w.lot('unique','choix',[[d,{},None]],neg=True)
            w.lot('S0','commun',[[d,{},1]],neg=True)
    def test_plan_avant_mesure(self):
        cases=construire(92,size=2)
        with Tube() as w:
            for arm in ('systeme','E','libre','quorum','piece','unique','selectif','preuve','S0'):
                plans=w.lot(arm,'plan',[visible(c) for c in cases])
                for c,p in zip(cases,plans):
                    self.assertEqual(p['J'],private_j(c['dossier']))
                    if arm in ('unique','piece'):self.assertEqual(len(p['exam']),1)
                    if arm=='S0':self.assertFalse(p['achat'])
                for mode in ('sans','commun','choix'):
                    items=[pack(c,arm,p,mode) for c,p in zip(cases,plans)]
                    outputs=w.lot(arm,mode,items)
                    self.assertEqual(outputs[::-1],w.lot(arm,mode,items[::-1]))
    def test_jumeaux(self):
        cases=construire(93,size=1)
        a,b=[r for r in cases if r['famille']=='jumeaux']
        self.assertNotEqual(a['verite'],b['verite'])
        self.assertEqual(visible(a),visible(b))
        self.assertEqual(a['blocs'],b['blocs'])
        self.assertEqual(a['lecture'],b['lecture'])
if __name__=='__main__':unittest.main(verbosity=2)
