"""Non-régression permanente de RC2. Aucun accès au lot de contrôle RC2."""
from pathlib import Path
import copy,sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parent))
import rc2 as R
import inverse
from rc2 import Fonds2 as Fonds,L,lire,sm,LOCAL

class Tests(unittest.TestCase):
    def setUp(self):
        z=lire("dev/entrees.json")
        self.reg=z["registre"];self.docs=z["notes"]
        self.m=Fonds(self.reg,self.docs)
    def sortie(self,texte,mem=None):
        q=dict(text=texte,access=LOCAL,id="dev")
        t=R.intention(q,self.reg,None)
        return (mem or self.m).decider(q,t)
    def test_brivon_q028_et_q026(self):
        z=L.lire("controle/entrees.json")
        r=z["registre"];m=Fonds(r,z["notes"])
        for q in z["questions"]:
            if q["id"] not in ["Q026","Q028"]:continue
            t=R.intention(q,r,None);x=m.decider(q,t)
            self.assertIn("exclusion",t["liaison"]["relations"])
            for o in (x,inverse.verifier(q,m,x)):
                self.assertEqual((o["etat"],o["refs"],o["champ"],o["valeur"]),("confirme",["N12a"],"masse","230"))
    def test_rc1_inverse_sur_q028(self):
        z=L.lire("controle/entrees.json")
        q=z["questions"][27]
        m=R.Fonds(z["registre"],z["notes"])
        o=m.decider(q,L.intention(q,z["registre"],None))
        self.assertEqual(o["valeur"],"85")
        veto=inverse.verifier(q,m,o)
        self.assertEqual(veto["etat"],"insuffisant")
        self.assertEqual(veto["inverse"]["reconstruites"][0]["relation"],"charge_utile")
        self.assertEqual(veto["contexte"],"")
    def test_nevria_q077_q078(self):
        z=L.lire("controle/entrees.json")
        r=z["registre"];m=Fonds(r,z["notes"])
        for q in z["questions"][76:78]:
            o=m.decider(q,R.intention(q,r,None))
            self.assertEqual((o["etat"],o["refs"]),("conflit",["N06a","N07a"]))
            self.assertEqual(o["diagnostic"],"conflit_demontre")
        self.assertEqual(m.etat(LOCAL)["fragments"]["N06a"]["original"],z["notes"][5]["texte"])
    def test_separation_et_exclusion(self):
        for forme in ("How much does Olfyne weigh with its load removed?","Que pèse Olfyne hors chargement ?",
                      "What does Olfyne weigh excluding the load?","Que pèse Olfyne sans sa marchandise ?"):
            with self.subTest(forme=forme):self.assertEqual(self.sortie(forme)["refs"],["D31Aa"])
    def test_cible_indirecte(self):
        for forme in ("Pivik inspects the wheel of Olfyne.","Pivik inspecte le fournisseur de Olfyne.",
                      "Pivik inspects the owner of the supplier of Olfyne.","Pivik examines a component of Olfyne."):
            with self.subTest(forme=forme):self.assertEqual(self.sortie(forme)["etat"],"insuffisant")
    def test_presence_inclusion_composition(self):
        for forme in ("Olfyne weighs 76 kg with its load.","Olfyne weighs 76 kg including the cargo.",
                      "La masse de Olfyne avec moteur installé est de 76 kg.",
                      "The combined weight of Olfyne and its battery is 76 kg.",
                      "Olfyne without a battery weighs 76 kg.","La masse de Olfyne en absence du filtre est de 76 kg."):
            with self.subTest(forme=forme):self.assertEqual(self.sortie(forme)["refs"],[])
    def test_condition_et_exception(self):
        for forme in ("Meldan has a capacity of 520 L unless closed.","Sauf en hiver, la capacité de Meldan est de 520 L.",
                      "If closed, Meldan has a capacity of 520 L."):
            self.assertEqual(self.sortie(forme)["etat"],"insuffisant")
    def test_quatre_etats_documentaires(self):
        for texte,diagnostic in [
                ("What is the flow rate of Arcalis?","conflit_demontre"),
                ("What is the stock of Sirod?","conflit_potentiel"),
                ("What is the stock of Thabor?","source_incomprise"),
                ("What is the fare of Meldan?","absence")]:
            x=self.sortie(texte)
            self.assertEqual(x["diagnostic"],diagnostic)
            if diagnostic!="conflit_demontre":self.assertEqual((x["etat"],x["refs"]),("insuffisant",[]))
    def test_conflit_avec_lecture_en_attente(self):
        d=dict(self.docs[2],id="TX",refs=["TXa"],texte="Arcalis — débit coloré de 31 L/min.")
        m=Fonds(self.reg,self.docs+[d])
        o=self.sortie("Quel est le débit de Arcalis ?",m)
        self.assertEqual((o["refs"],o["attente"]),(["D31Ca","D31Da"],["TXa"]))
        self.assertNotIn("TXa",o["contexte"])
    def test_temps(self):
        z=copy.deepcopy(self.docs);z[3]["fin"]=self.reg["au"]
        m=Fonds(self.reg,z)
        self.assertEqual(self.sortie("Quel est le débit de Arcalis ?",m)["refs"],["D31Ca"])
    def test_inverse_independante(self):
        m=self.m.etat(LOCAL)
        f=inverse.reconstruire(m["admis"]["D31Aa"],m["fragments"]["D31Aa"])
        self.assertEqual((f["relation"],f["sujet"]),("exclusion","Olfyne"))
        o=self.sortie("Que pèse Olfyne à vide ?")
        for t in ("Que pèse Meldan à vide ?","If empty, what does Olfyne weigh?",
                  "What is the payload of Olfyne?","On 2040-01-01, what does Olfyne weigh when empty?"):
            q=dict(text=t,access=LOCAL)
            self.assertFalse(inverse.verifier(q,self.m,o)["refs"])
    def test_controle_acces(self):
        with self.assertRaises(PermissionError):R.intention(dict(text="X"),self.reg,None)
        with self.assertRaises(PermissionError):self.m.etat("externe")
        with self.assertRaises(PermissionError):self.m.sauvegarder("externe")
        self.assertNotIn("HORS_PERIMETRE_X31",str(self.m.etat(LOCAL)))
        d=copy.deepcopy(self.docs[0]);d["droits"]=["interdit",LOCAL]
        z=Fonds(self.reg,[d]).etat(LOCAL)
        self.assertNotIn("D31Aa",str(z));self.assertNotIn("76 kg",str(z));self.assertFalse(z["admis"])
    def test_retrait_et_restauration(self):
        raw,h=self.m.sauvegarder(LOCAL)
        self.assertNotIn(b"HORS_PERIMETRE_X31",raw)
        self.assertEqual(self.m.etat(LOCAL),Fonds.restaurer(raw,h,LOCAL).etat(LOCAL))
        self.assertNotIn("D31Fa",str(Fonds.restaurer(raw,h,LOCAL,["D31F"]).etat(LOCAL)))
        with self.assertRaises(ValueError):Fonds.restaurer(raw+b"X",h,LOCAL)
    def test_budget(self):
        q=dict(text="Quel est le débit de Arcalis ?",access=LOCAL);t=R.intention(q,self.reg,None)
        x=self.m.decider(q,t);n=x["octets"]
        self.assertEqual(x,self.m.decider(q,t,n))
        self.assertEqual(self.m.decider(q,t,n-1)["refs"],[])
    def test_sondes_anterieures(self):
        r=L.lire("../MNEMOS-0129-AXIOM/dev/registre.json");m=Fonds(r,L.lire("../MNEMOS-0129-AXIOM/dev/notes.json"))
        for k,t in L.lire("../MNEMOS-0129-AXIOM/mesures/sondes_apres_e1.json").items():
            if k not in ("S01","S02","S03","S04","S05","S06","S07","S08"):continue
            q=dict(text=t["texte"],access=LOCAL)
            z=m.decider(q,R.intention(q,r,None))
            self.assertEqual((z["etat"],z["refs"]),(t["attendu"],t["refs"]))
if __name__=="__main__":
    sm.limiter_reseau()
    unittest.main(verbosity=2)
