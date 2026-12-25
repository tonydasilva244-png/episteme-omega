"""RC2 • Adaptation locale du contrat de RC1. Aucune écriture dans les dépendances."""
import copy,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
RC1=ROOT.parent/"MNEMOS-ALPHA-5-LOGOS"
sys.path.insert(0,str(RC1))
import logos as L
from logos import LOCAL,sm,base,rel,detecte,TYPES
from fonds import Fonds,autoriser,BUDGET

def lire(nom):
    return json.loads((ROOT/nom).read_text(encoding="utf-8"))

# Le déterminant peut varier, mais la tête exclue doit être identifiée.
DET=r"(?:(?:the|any|its|all|their|his|her|a|an|un|une|son|sa|ses|le|la|les|tout|toute|des|du|aucune?|leur|leurs)\s+){0,2}"
CHARGE=r"(?:cargo|freight|load|payload|chargement|cargaison|marchandises?|fret|charge utile)"
EXC=rf"\b(?:sans|without|excluding|hors|a l'exclusion de)\s+{DET}{CHARGE}\b"
SEP=rf"\b(?:une fois |apres |with |once )?{DET}{CHARGE}\s+(?:retiree?s?|enlevee?s?|dechargee?s?|removed|unloaded|taken off)\b"
MASS=r"pese\w*|poids|masse|weigh\w*|heavy|kg|kilograms?|kilogrammes?"
PORTEES={
 "inclusion":r"avec|including|inclus\w*|comprenant|together with|loaded|chargee?s? comprises?|y compris|includes?|containing|plus its|with",
 "exclusion":r"sans|without|hors|exclu\w*|excluding|excepting|absen\w*|lacks?|depourvu\w*|privee?s?",
 "presence":r"presence|present\w*|fitted|equipped|muni\w*|equipe de|installed|installe\w*|en place",
 "separation":r"retiree?s?|detache\w*|separe\w*|removed|detached|separate\w*|disconnected|unloaded|enlevee?s?|taken off",
 "composition":r"compose\w*|consists?|consisting|assembled|assemble\w*|combines?|combined|reunis?|ensemble|made up|constitue\w*|sum of",
 "condition":r"si|a condition|en cas|if|unless|provided|assuming|lorsque|whenever|only when|seulement quand",
 "exception":r"sauf|a moins|excepte\w*|exception\w*|except\w*|unless|other than|hormis",
 "possession":r"appartien\w*|possesseur\w*|proprietaire\w*|belongs?|owns?|owner\w*|supplier\w*|fournisseur\w*|possessed|fabricant\w*|manufacturer\w*",
 "composant":r"piece\w*|composant\w*|component\w*|module interne|element\w*|moteur\w*|engine\w*|battery|batterie\w*|valve\w*|vanne\w*|auxiliaire\w*|auxiliary|compart\w*|roue\w*|wheels?|part of|partie\w*|filter\w*|filtre\w*|capteur\w*|sensor\w*|pompe\w*|pump\w*"
}
def analyser(q,reg):
    autoriser(q.get("access"))
    s=rel.norm(q["text"])
    mask=s
    for name in reg["sujets"]+sum(reg["noms"].values(),[]):
        mask=re.sub(r"\b"+re.escape(rel.norm(name))+r"\b"," ",mask)
    motifs={k:re.findall(r"\b(?:"+p+r")\b",mask) for k,p in PORTEES.items()}
    tags={k for k,x in motifs.items() if x}
    if detecte(mask,r"absence|absent\w*|missing|manquant\w*"):tags.add("absence")
    if detecte(mask,r"no (?:load|cargo|freight)|aucun chargement|aucune cargaison"):tags.add("exclusion")
    if re.search(SEP,mask):tags.discard("inclusion")
    if detecte(mask,"vide|empty|unladen|tare|unloaded"):tags.add("exclusion")
    permis=set()
    sens=s
    if detecte(mask,MASS) or detecte(mask,"empty|vide|unladen|tare|unloaded"):
        if re.search(SEP,mask):
            sens=re.sub(SEP,"empty",sens);permis.update(["separation","exclusion"])
        if re.search(EXC,mask):
            sens=re.sub(EXC,"empty",sens);permis.add("exclusion")
        if detecte(mask,r"vide|empty|unladen|tare|unloaded") and not detecte(mask,r"without|sans|hors|except\w*|excluding|absen\w*"):
            permis.update(["exclusion","separation"])
    # Le complément ne doit jamais être déduit du seul fait qu'une réponse existe.
    reste=tags-permis
    if "exclusion" in permis and detecte(sens,r"without|sans|hors|except\w*|excluding|absen\w*"):reste.add("exclusion")
    if "separation" in permis and detecte(sens,r"removed|retiree?s?|detache\w*|detached|separe\w*"):reste.add("separation")
    # La possession grammaticale d'un attribut direct n'implique pas un changement d'objet.
    if re.search(r"\b\w+'s\s+(?:owner|supplier|manufacturer|operator|parent)\b",s):reste.add("possession");tags.add("possession")
    return dict(original=q["text"],texte=sens,relations=sorted(tags),blocages=sorted(reste),
                indices={k:x for k,x in motifs.items() if x})

def intention(q,reg,local):
    lien=analyser(q,reg)
    mod=dict(q,text=lien["texte"])
    if lien["blocages"]:
        a=L.preparer(mod,reg)
        t=dict(profil=a,active=False,route="relation non documentée",avis=None,
               interpretation=dict(etat="insuffisant",champ=None,cause="relation non documentée",examines=0))
    else:t=L.intention(mod,reg,local)
    t["liaison"]=lien
    return t

def arret(cause):
    return dict(etat="insuffisant",refs=[],cause=cause,contexte="",octets=0)

class Fonds2(Fonds):
    """Conserve la prose d'origine. Une incertitude ne rejoint jamais l'index de preuve."""
    def _document(self,d):
        super()._document(d)
        if d["id"] not in self._docs:return
        for k in self._docs[d["id"]]["refs"]:
            r=self._frags[k];s=r["sujet"];texte=r["original"]
            if not s or r["etat"]=="non_admis":continue
            liaison=analyser(dict(text=texte,access=LOCAL),self._reg)
            r["relations"]=liaison["relations"]
            if liaison["blocages"] and k in self._admis:
                x=self._admis.pop(k)
                self._index[s,x["champ"]].remove(x)
                self._incertains[s].append(k)
                r.update(etat="a_revoir",cause=["relation de source non démontrée"])
            if r["etat"]!="a_revoir" or liaison["blocages"]:continue
            # Admettre seulement les déclarations explicites d'attribution d'une mesure.
            # Exiger un sujet unique et un couple type-valeur inchangé après normalisation.
            if r.get("portee")!=["residu"] or len(r["candidats"])!=1 or not r.get("valeur_candidate"):continue
            original=rel.norm(texte)
            if rel.tags(original,self._reg["sujets"])!=[s]:continue
            corrige=re.sub(r"\bis (?:listed|recorded|reported|given|specified) for\b","for",original)
            corrige=re.sub(r"\b(?:est indiquee?|est enregistree?|est donnee?) pour\b","pour",corrige)
            if original==corrige:continue
            a=L.preparer(dict(text=corrige,access=LOCAL),self._reg,source=True)
            if (L.statut_profil(a)!="unique" or a["props"]!=r["candidats"] or a["portee"] or
                a["question"] or a["op"]!="=" or a["neg"] or a["explicite"] or a["valeur"]!=r["valeur_candidate"]):continue
            p=a["props"][0]
            if TYPES[p]!=a["valeur"][0]:continue
            row=dict(id=k,source=d["id"],sujet=s,champ=p,valeur=a["valeur"][1],debut=d["debut"],fin=d["fin"])
            r["premiere_lecture"]={j:r[j] for j in ("cause","portee","residus")}
            r.update(etat="extrait",cause=[],portee=[],residus=[],normalisation=corrige)
            self._incertains[s].remove(k)
            self._admis[k]=row;self._index[s,p].append(row)

    def decider(self,q,t,budget=BUDGET):
        autoriser(q.get("access"))
        lien=analyser(q,self._reg)
        if lien!=t.get("liaison"):return arret("rupture de conservation")
        if lien["blocages"]:return arret("relation non documentée")
        mod=dict(q,text=lien["texte"])
        if not L.conforme(mod,self._reg,t):return arret("rupture de conservation")
        i=t["interpretation"]
        if i["etat"]!="unique":return super().decider(mod,t,budget)
        a=t["profil"];s=a["sujets"][0];p=i["champ"];jour=a["instant"]
        valides=[x for x in self._index.get((s,p),()) if x["debut"]<=jour<x["fin"]]
        valeurs={x["valeur"] for x in valides}
        candidats=[];partiels=[];ecartes=[]
        for k in self._incertains.get(s,()):
            r=self._frags[k];d=self._docs[r["source"]]
            if not d["debut"]<=jour<d["fin"] or (r["candidats"] and p not in r["candidats"]):continue
            if set(r["portee"]) & {"condition","hypothese","passe","projet","seuil","relation","secondaire"}:
                ecartes.append(k);continue
            partiels.append(k)
            v=r.get("valeur_candidate")
            if (r["candidats"]==[p] and v and v[0]==TYPES[p] and r["portee"]==["residu"]
                and not r.get("relations") and len(r["cause"])==2 and r["cause"][0]=="portée non démontrée"):
                candidats.append(v[1])
        meta=dict(attente=partiels,hors_portee=ecartes)
        if len(valeurs)>1:
            classe="conflit_demontre"
        elif partiels:
            potentiel=len(valeurs|set(candidats))>1
            classe="conflit_potentiel" if potentiel else "source_incomprise"
            return dict(arret(classe),diagnostic=classe,**meta)
        elif not valides:
            classe="source_incomprise" if self._orphelins else "hors_portee" if ecartes else "absence"
            return dict(arret(classe),diagnostic=classe,**meta)
        else:classe="preuve"
        # Une divergence entre deux sources valides reste démontrée même si une
        # troisième attend une relecture. Ne citer que les preuves établies.
        vue=copy.copy(self)
        vue._incertains=type(self._incertains)(list)
        out=Fonds.decider(vue,mod,t,budget)
        return dict(out,diagnostic=classe if out["refs"] else "retenu",**meta)
