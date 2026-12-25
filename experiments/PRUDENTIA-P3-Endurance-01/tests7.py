from tests6 import *
from signaux import signaux,realiser
from lecture import demande,lire
from series7 import paquet,req
import subprocess,sys
from etat import D
class Signaux(unittest.TestCase):
    def test_budget_et_marges(self):
        for r in (.06,.26,.55):
            for seed in range(200,204):
                rows=list(signaux(seed,r,25))
                for s in ('juste','faux','refus'):
                    self.assertEqual(len(set(sum(c['pannes'][i] for c in rows if c['statut']==s) for i in range(3))),1)
                for c in rows:
                    if not demande(c['entree']):continue
                    y=c['verite']
                    for reg in ('commun','separe','perime'):
                        v=paquet(c,reg,'zero')
                        self.assertEqual(len(v),3)
                        self.assertEqual(lire('zero',c['entree'],v)['pub']==y,reg!='perime' or not c['pannes'][0])
    def test_rejet(self):
        p=subprocess.Popen([sys.executable,'-I','-B','-X','utf8',str(D/'lecture.py')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        try:
            d=[.7,1.,.35,1,'second']
            for key in ['famille','id','classe','verite','defaut']:
                self.assertEqual(req(p,'offre',[d+[key]]),'rejet')
            self.assertEqual(req(p,'zero',[[d,[1,1,1,1]]]),'rejet')
            self.assertEqual(req(p,'direct',[[d,None]]),'rejet')
            self.assertEqual(req(p,'direct',[[d,[1.,1.,-1.]]])[0]['pub'],1)
        finally:p.stdin.close();p.stdout.close();self.assertEqual(p.wait(timeout=5),0)
    def test_jumeaux_bruts(self):
        c=[r for r in signaux(294,.3) if r['famille']=='jumelle']
        for x,y in zip(c[::2],c[1::2]):
            self.assertNotEqual(x['verite'],y['verite'])
            self.assertEqual(x['entree'],y['entree'])
            self.assertIsNone(realiser(x,'commun'))
if __name__=='__main__':unittest.main(verbosity=2)
