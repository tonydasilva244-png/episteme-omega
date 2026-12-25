"""Reconstruction par la preuve. Cette expérience peut seulement retirer une conclusion."""
import re
from decimal import Decimal
from rc2 import rel,LOCAL,autoriser,arret,TYPES,detecte
# Libellé de la question canonique et relation réellement couverte par un fait.
CHAMPS={
 "capacite":("Quelle est la capacité maximale de","borne"),
 "stock":("Quelle quantité est présente dans","mesure"),
 "debit":("Quel est le débit de","flux"),
 "pilote":("Qui exploite","exploitation"),
 "audit":("Qui inspecte","inspection"),
 "depart":("Quelle est l'origine de","origine"),
 "arrivee":("Quelle est la destination de","destination"),
 "tarif":("Quel est le tarif de","prix"),
 "duree":("Quelle est la durée du trajet de","duree"),
 "masse":("Quelle est la masse de l'objet sans chargement pour","exclusion"),
 "charge":("Quelle charge utile peut transporter","charge_utile")}
def reconstruire(fait,fragment):
    """Fonction pure, sans question, intention, grille ou score de modèle en entrée."""
    lib,relation=CHAMPS[fait["champ"]]
    return dict(question=lib+" "+fait["sujet"]+" ?",sujet=fait["sujet"],relation=relation,
        champ=fait["champ"],type=TYPES[fait["champ"]],valeur=fait["valeur"],
        intervalle=[fait["debut"],fait["fin"]],conditions=[],ref=fait["id"],source=fait["source"],
        extrait=fragment["original"])

# Lecture indépendante du texte brut, distincte du classement E5 et de la
# dérivation de RC1. La présence d'un domaine ne suffit pas pour l'identifier.
def demande(texte,reg):
    s=rel.norm(texte)
    ss=rel.tags(s,reg["sujets"])
    dates=rel.DATE.findall(s)
    instant=dates[0] if dates else reg["au"]
    erreurs=[]
    if len(ss)!=1:erreurs.append("cible non unique")
    if len(dates)>1 or detecte(s,"avant|apres|before|after|previous|prochain|future|forthcoming|planned|next|hier|demain"):
        erreurs.append("période non démontrée")
    if detecte(s,"unless|if|provided|except|assuming|si|sauf|hormis|condition|lorsque|whenever"):
        erreurs.append("restriction non documentée")
    if detecte(s,r"proprietaire\w*|owner\w*|part of|composant\w*|supplier\w*|fournisseur\w*|component\w*|together|including|avec|y compris"):
        erreurs.append("relation indirecte")
    excl=detecte(s,r"sans|without|excluding|removed|retire\w*|exclu\w*|hors|offloaded|stripped")
    vide=detecte(s,r"empty|vide|tare|unladen|unloaded|decharge\w*")
    cargo=detecte(s,r"cargo|load|freight|payload|chargement|cargaison|marchandises?|fret|charge")
    poids=detecte(s,r"weight|weigh\w*|masse|poids|pes\w*|heavy|kg|kilos?")
    champs=set()
    if vide or (excl and poids and cargo):champs.add("masse")
    elif cargo and not excl:champs.add("charge")
    if excl and not (poids and cargo):erreurs.append("complément exclu non couvert")
    if detecte(s,r"flow|debit\w*|l/min|per minute|par minute|chaque minute"):champs.add("debit")
    elif detecte(s,r"capacity|capacite|contenance|tank|volume|litres?|liters?|storage|eau|water|stockage|stock|contains?|contient|hold|jauge|inventory"):
        if detecte(s,r"capacit\w*|contenance|maximum|maximal\w*|limite|limit|plein\w*|full|hold|plafond|can store|peut contenir|fit\w*"):
            champs.add("capacite")
        elif detecte(s,r"stocks?|contien\w*|contains?|current\w*|remaining|remains|actuel\w*|left|measured|mesur\w*|maintenant|jauge|inventory|reste|encore|now"):
            champs.add("stock")
    for p,r in {
        "audit":r"inspect\w*|audit\w*|control\w*|check\w*|verifi\w*",
        "pilote":r"exploit\w*|ger\w*|gestion|dirig\w*|pilot\w*|operat\w*|manag\w*|runs?|running",
        "depart":r"depart\w*|origine|origin|first|premier\w*|quitte|starts?|leaves?|embarquer|set off",
        "arrivee":r"arriv\w*|destination|ends?|final\w*|termin\w*|deb[ae]rqu\w*|aboutit",
        "tarif":r"fare|price|cost\w*|tarif|prix|cout\w*|depense\w*|money|pay|montant|credits?|billet",
        "duree":r"dure\w*|delay|delai|how long|trav[ae]l time|temps|takes?|time span|duration"
        }.items():
        if detecte(s,r):champs.add(p)
    if len(champs)!=1:erreurs.append("propriété indécidable")
    # Vérifier la direction des rôles et les assertions quantitatives à partir du texte.
    agents=rel.tags(s,reg["noms"]["agent"])
    if agents and len(ss)==1:
        if len(agents)!=1 or ((s.index(rel.norm(ss[0]))<s.index(rel.norm(agents[0])))!=detecte(s,r"par|by")):
            erreurs.append("rôle non établi")
    return dict(sujets=ss,champs=sorted(champs),date=instant,erreurs=erreurs)

def verifier(q,mem,out):
    autoriser(q.get("access"))
    if not out["refs"]:return out
    # Avant toute analyse de la demande, reconstruire le sens de chaque justificatif.
    preuves=[reconstruire(mem._admis[k],mem._frags[k]) for k in out["refs"]]
    d=demande(q["text"],mem._reg)
    motifs=list(d["erreurs"])
    for f in preuves:
        if [f["sujet"]]!=d["sujets"]:motifs.append("entité")
        if [f["champ"]]!=d["champs"]:motifs.append("champ ou relation")
        if not f["intervalle"][0]<=d["date"]<f["intervalle"][1]:motifs.append("intervalle")
    if out["etat"] in ("confirme","refute") and not q["text"].rstrip().endswith("?"):
        s=rel.norm(q["text"])
        vals=rel.QTY.findall(s)
        if vals:
            x,u=vals[0];dim,mul=rel.UNIT[u]
            if len(vals)!=1 or dim!=preuves[0]["type"]:motifs.append("unité")
            else:
                x=Decimal(x.replace(",","."))*Decimal(mul)
                y=Decimal(preuves[0]["valeur"])
                op="="
                for test,exp in ((">=","at least|au moins|not less than"),("<=","at most|au plus|no more than"),
                                 (">",r"above|depasse\w*|over|exceeds?|plus de|more than"),("<","moins de|under|less than|below")):
                    if detecte(s,exp):op=test;s=re.sub(exp," ",s);break
                neg=detecte(s,r"pas|not|false|faux|no|different\w*")
                if (rel.CMP[op](y,x)!=neg)!=(out["etat"]=="confirme"):motifs.append("assertion")
        elif preuves[0]["type"] in ("agent","lieu"):
            cibles=rel.tags(s,mem._reg["noms"][preuves[0]["type"]])
            vrai=(cibles==[preuves[0]["valeur"]])!=detecte(s,r"pas|not|false|faux")
            if len(cibles)!=1 or vrai!=(out["etat"]=="confirme"):motifs.append("assertion nominale")
        else:motifs.append("valeur non comprise")
    # Les reconstructions constituent un journal de laboratoire local, hors
    # contexte documentaire. Un veto ne retourne aucun extrait dans ce contexte.
    trace=dict(reconstruites=preuves,lecture=d,ecarts=sorted(set(motifs)))
    if motifs:
        return dict(arret("équivalence non établie"),inverse=trace,diagnostic="veto",
                    attente=out.get("attente",[]),hors_portee=out.get("hors_portee",[]))
    return dict(out,inverse=trace)
