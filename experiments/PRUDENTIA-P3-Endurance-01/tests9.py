from tests8 import *
from mondes9 import produire
from deuxzeros import choix
class DeuxReferences(unittest.TestCase):
    def test_inobservabilite(self):
        for pair in produire(1234):
            a,b=pair
            if a['famille'] in ('inconnue','attestation_fausse'):
                self.assertEqual(a['public'],b['public'])
                self.assertNotEqual(a['verite'],b['verite'])
                self.assertEqual(choix(a['public']),choix(b['public']))
    def test_frontiere(self):
        self.assertIsNone(choix([1,450,100,250,[0,450,0]])['condition'])
        self.assertEqual(choix([1,451,100,250,[0,451,0]])['condition'],1)
        self.assertIsNone(choix([1,451,100,250,[0,0,0]])['condition'])
        for key in ('verite','paire','famille','oracle','rupture'):
            with self.assertRaises(ValueError):choix([1,451,100,250,[0,451,0],key])
    def test_attestation(self):
        d=[1,1200,100,None,[0,-1200,0]]
        self.assertIsNone(choix(d)['condition']);self.assertEqual(choix(d)['maintien'],1)
        d[3]=0;self.assertEqual(choix(d)['condition'],0)
if __name__=='__main__':unittest.main(verbosity=2)
