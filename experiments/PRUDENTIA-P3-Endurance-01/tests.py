import unittest,copy,math
from controles import grille,audit,proprietes
from evaluation import Canal,private_j
from generateur import lots
from decideur import plan,observation,sortie,juge
class Verification(unittest.TestCase):
    def setUp(self):self.d=next(lots([81],1))['dossier']
    def test_formule(self):self.assertEqual(grille()[1]['inverse_micro'],1271)
    def test_frontieres(self):self.assertEqual(sum(audit().values()),6144)
    def test_stabilite(self):self.assertEqual(proprietes(),432)
    def test_rejet_prive(self):
        with Canal() as w:
            x=self.d
            for key in ['verite','id','famille','paire','lecture','options','oracle','graine','latent']:
                w.ask(dict(x,**{key:0}),'preuve','plan',neg=True)
                w.ask(dict(x,offre=dict(x['offre'],**{key:0})),'preuve','plan',neg=True)
            w.ask(x,'preuve','plan',.3,neg=True)
            w.ask(x,'S0','choix',.3,neg=True)
            w.ask(x,'preuve','retrait',.3,neg=True)
    def test_invariance_privee(self):
        with Canal() as w:
            test=next(lots([82],1));copycase=copy.deepcopy(test)
            copycase.update(verite=1-test['verite'],famille='masque',lecture=999,paire=-1)
            for phase in ('plan','retrait'):
                self.assertEqual(w.ask(test['dossier'],'selectif',phase),w.ask(copycase['dossier'],'selectif',phase))
    def test_jumeaux(self):
        a,b=[r for r in lots([83],1) if r['famille']=='jumeaux']
        self.assertNotEqual(a['verite'],b['verite']);self.assertEqual(a['dossier'],b['dossier'])
        self.assertEqual(a['lecture'],b['lecture'])
    def test_suffisance(self):
        o=dict(a=1,rayon=.35,date=1,origine='capteur2',prix=1)
        self.assertEqual(observation(o,-1),0)
        self.assertIsNone(observation(o,0))
        for kw in [dict(a=.35),dict(origine='initiale'),dict(date=0),dict(prix=2)]:
            p=dict(o,**kw);self.assertFalse(private_j({'offre':p}));self.assertIsNone(observation(p,1))
    def test_retrait(self):
        for r in lots([84],2):
            d=r['dossier'];m=plan(d,'S0');self.assertFalse(m['achat'])
            j=juge(d,'S0',None,m);self.assertEqual(j['x'],d['x'])
    def test_ouverture(self):
        for r in lots([85],3):
            d=r['dossier'];p=plan(d,'libre');z=sum(d['zone'])/3
            if plan(d,'E')['voie'] in ('garder','robuste'):
                self.assertEqual(p['voie'],plan(d,'E')['voie'])
            elif abs(z)>1.5 and sum(y*z>0 for y in d['zone'])>=2:self.assertEqual(p['voie'],'alternative')
            elif d['P']>12 or d['H']>7:self.assertEqual(p['voie'],'grille')
            else:self.assertEqual(p['voie'],plan(d,'E')['voie'])
if __name__=='__main__':unittest.main(verbosity=2)
