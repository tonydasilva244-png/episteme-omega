from tests7 import *
from series7 import invariant
class Controle(unittest.TestCase):
    def test_plafond(self):
        a=dict(oracle=1,exact=0,perte=0)
        self.assertTrue(invariant(a,dict(a,oracle=0)))
        self.assertFalse(invariant(a,dict(a,oracle=0,exact=1)))
        self.assertFalse(invariant(a,dict(a,perte=1)))
if __name__=='__main__':unittest.main(verbosity=2)
