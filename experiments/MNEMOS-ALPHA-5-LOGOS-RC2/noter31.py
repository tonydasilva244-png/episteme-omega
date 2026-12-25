"""Notation figée avant le contrôle. Aucun filtrage de demandes après l'essai."""
from pathlib import Path
import math,statistics as st,sys,collections
sys.path.insert(0,str(Path(__file__).resolve().parent))
import banc31 as b
from rc2 import lire,LOCAL,TYPES,sm

from fonds import BUDGET
import noter29 as ref
ABST={"insuffisant","clarifier"}
FIXE={"confirme","refute"}

def ratio(a,b):return a/b if b else None

def explicites(t):
    i=t["intention"];p=i["profil"]
    if "liaison" in i:return set(i["liaison"]["relations"])
    # Seuls les indices sémantiques structurés de RC1 comptent, jamais les mots bruts.
    r=set()
    if "vide" in p["notions"]:r.add("exclusion")
    if p["condition"]:r.add("condition")
    if "relation" in p["portee"]:r.add("possession")
    return r

def evaluer(t,g,au,facts):
    a=t["intention"];p=a["profil"];y=t["sortie"]
    base=ref.intention(a,g)
    if a.get("liaison",{}).get("blocages") and len(p["props"])==1:
        base["prop"]=p["props"][0]
        if base["prop"]==g["prop"]:base["ecarts"]=[k for k in base["ecarts"] if k!="propriete"]
    rels=explicites(t);demandes=set(g["relations"])
    pertes=sorted(demandes-rels)
    extra=[x for x in g["portee"] if x not in p.get("portee",[])]
    conditions={}
    for champ,present in (("polarite",g["neg"]),("condition",g["condition"]),
                          ("role",g.get("inverse")),("comparaison",g["op"]!="="),
                          ("date",g["date"]!=au),("valeur",g["val"] is not None)):
        if present:conditions[champ]=champ not in base["ecarts"]
    for k in g["portee"]:conditions[k]=k not in extra
    attendus=set(g["refs"]);obs=set(y["refs"])
    etat=y["etat"];ok=etat==g["etat"] and attendus==obs
    if etat in FIXE:
        ok=ok and bool(obs) and all(k in facts and
              [y["sujet"],y["champ"],y["valeur"]]==[facts[k][n] for n in ("sujet","champ","valeur")]
              for k in obs)
    return dict(prop=base["prop"],ecarts=base["ecarts"]+extra+pertes,intention=not (base["ecarts"] or extra or pertes),
                relations=sorted(rels),r_ok=len(demandes&rels),r_total=len(demandes),r_plus=len(rels-demandes),
                diagnostic=y.get("diagnostic",y["etat"] if y["etat"]=="conflit" else y["cause"]),
                veto=bool(y.get("inverse",{}).get("ecarts")),
                conflit_refuse=etat in ABST and g["etat"]=="conflit",
                contraintes=conditions,conserve=sum(conditions.values()),total=len(conditions),
                exact=ok,etat=etat,refs=sorted(obs),vp=len(obs&attendus),fp=len(obs-attendus),fn=len(attendus-obs),
                faux_oui=etat=="confirme" and not ok,faux_non=etat=="refute" and not ok,
                refus_juste=etat in ABST and g["etat"] in ABST,
                refus_indu=etat in ABST and g["etat"] in FIXE,refus=etat in ABST,
                manque_ok=etat==g["etat"]=="insuffisant" and not obs,
                active=a["active"],cause=y["cause"],octets=y.get("octets"))

def total(rows):
    a={k:sum(r[k] for r in rows) for k in ["intention","exact","r_ok","r_total","r_plus","veto","conflit_refuse","conserve","total","vp","fp","fn",
        "faux_oui","faux_non","refus_juste","refus_indu","refus","manque_ok","active"]}
    tp,fp,fn=a["vp"],a["fp"],a["fn"]
    return dict(a,n=len(rows),precision=ratio(tp,tp+fp),rappel=ratio(tp,tp+fn),
                f1=ratio(2*tp,2*tp+fp+fn),etats=dict(collections.Counter(r["etat"] for r in rows)))

def performance(run):
    times=collections.defaultdict(list)
    for t in run["mesures"]:
        if t["tour"]:times[t["id"]].append(t["total"])
    x=sorted(st.median(row) for row in times.values())
    assert len(x)==len(run["sorties"]) and all(len(row)==3 for row in times.values())
    return dict(mediane=st.median(x),p95=x[math.ceil(.95*len(x))-1],moyenne=st.mean(x),
                ram=run["ram"],froid=run["froid"],ingestion=run["ingestion_ms"],init=run["init_ms"])

def noter(lot,serie):
    if not serie.isalnum():raise ValueError("Série invalide")
    hashes=b.gel(lot);p="mesures/"+lot+"_"+serie+"_"
    data=lire(lot+"/entrees.json");gold=lire(lot+"/grille.json")
    g=gold["questions"];facts=gold["faits"]
    questions={q["id"]:q for q in data["questions"]}
    assert set(questions)==set(g) and len(questions)==len(data["questions"])
    groupes=collections.defaultdict(list)
    for k,t in g.items():
        lang=questions[k]["lang"]
        for code in ("total",lang,t["fam"],t["fam"]+"_"+lang,"attendu_"+t["etat"]):
            groupes[code].append(k)
        if t["portee"]:groupes["modifie"].append(k)
        if t["etat"] in FIXE:groupes["tranchable"].append(k)
        if t["etat"] in ABST:groupes["refus_attendu"].append(k)
        assert all(facts[r]["champ"]==t["prop"] and facts[r]["sujet"] in t["sujets"] and
                   facts[r]["debut"]<=t["date"]<facts[r]["fin"] for r in t["refs"])
        assert bool(t["refs"])==(t["etat"] not in ABST)
    bilan=dict(gel=hashes,stats={},extraction={},performances={},cas={},budget={})
    for mode in b.MODES:
        run=lire(p+mode+".json");assert run["gel"]==hashes and run["mode"]==mode
        assert set(run["sorties"])==set(g) and len(run["mesures"])==4*len(g)
        rows={k:evaluer(run["sorties"][k],g[k],data["registre"]["au"],facts) for k in g}
        bilan["cas"][mode]=rows
        bilan["stats"][mode]={grp:total([rows[k] for k in ks]) for grp,ks in groupes.items()}
        bilan["performances"][mode]=performance(run)
        admis=run["index"]["admis"]
        exacts={k for k in admis if admis[k]==facts.get(k)}
        bilan["extraction"][mode]=dict(attendus=len(facts),extraits=len(admis),exacts=len(exacts),
               fidelite=ratio(len(exacts),len(admis)),exhaustivite=ratio(len(exacts),len(facts)),
               ajouts_ou_divergences=sorted(admis.keys()-exacts),manquants=sorted(facts.keys()-exacts))
        if mode in b.MODES:
            raw=[t["sortie"] for t in run["sorties"].values()]
            bilan["budget"][mode]=dict(maximum=max(x["octets"] for x in raw),
                depassements=sum(x["octets"]>BUDGET or x["octets"]!=len(x["contexte"].encode()) for x in raw),
                blocages=sum(x["cause"].startswith("budget") for x in raw))
        count=bilan["stats"][mode]["total"]
        assert count["refus"]==count["refus_indu"]+count["refus_juste"]+count["conflit_refuse"]
        assert count["refus"]==sum(count["etats"].get(c,0) for c in ABST)
        count["rappel_refus"]=ratio(count["refus_juste"],len(groupes["refus_attendu"]))
        count["precision_refus"]=ratio(count["refus_juste"],count["refus"])
        count["matrice"]={att:dict(collections.Counter(rows[k]["etat"] for k in g if g[k]["etat"]==att))
                          for att in sorted(set(t["etat"] for t in g.values()))}
    def delta(m,n):
        a,z=bilan["cas"][m],bilan["cas"][n]
        return dict(gains=[k for k in g if z[k]["exact"] and not a[k]["exact"]],
          pertes=[k for k in g if a[k]["exact"] and not z[k]["exact"]],
          oui_corriges=[k for k in g if a[k]["faux_oui"] and not z[k]["faux_oui"]],
          nouveaux_oui=[k for k in g if z[k]["faux_oui"] and not a[k]["faux_oui"]],
          veto=[k for k in g if z[k]["veto"]])
    bilan["effets"]={m+"_"+n:delta(m,n) for m,n in (("R1","R1I"),("R2","R2I"),("R1","R2"),("R1","R2I"))}
    for m in ("R1","R2"):
        a=lire(p+m+".json");z=lire(p+m+"I.json")
        assert a["index"]==z["index"]
        for k,r in a["sorties"].items():
            y=z["sorties"][k]
            assert r["intention"]==y["intention"]
            if not y["sortie"].get("inverse",{}).get("ecarts"):
                assert r["sortie"]=={key:value for key,value in y["sortie"].items() if key!="inverse"}
    t=bilan["effets"]["R2_R2I"]
    u=bilan["stats"]
    choisi="R2I" if (t["gains"] or t["oui_corriges"]) and not (t["pertes"] or t["nouveaux_oui"]) and u["R2I"]["total"]["f1"]>=u["R2"]["total"]["f1"] else "R2"
    bilan["retenu"]=choisi
    b.sauver(p+"bilan.json",bilan)
    for mode,t in bilan["stats"].items():
        v=t["total"]
        print(mode,[(k,v[k]) for k in ("intention","exact","f1","faux_oui","veto")])
    print("Retenu",choisi)
if __name__=="__main__":
    sm.limiter_reseau()
    noter(*sys.argv[1:])
