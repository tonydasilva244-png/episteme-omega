"""Sommes binomiales finies. Aucun tirage, courbe, modèle ni appel réseau.
Python standard. Sortie JSON reproductible, éventuel fichier de sortie créé une seule fois.
Les calculs idéalisés ne représentent pas le rééchantillonnage hiérarchique P3.
"""
import json
from pathlib import Path
from math import comb, log, ceil, sqrt
from functools import lru_cache
import sys
from fractions import Fraction as F

@lru_cache(None)
def pmf(n,a,b):
    # Chaque terme a même dénominateur b**n. Les 0**0 valent 1.
    coefs=tuple(comb(n,k)*a**k*(b-a)**(n-k) for k in range(n+1))
    assert sum(coefs)==b**n
    return coefs

@lru_cache(None)
def cutoff(m, p0, tail):
    """Plus petit nombre de victoires dont la queue sous p0 est au plus tail."""
    a,b=p0.numerator,p0.denominator
    terms=pmf(m,a,b)
    tot=0
    for k in range(m,-1,-1):
        tot+=terms[k]
        if tot*tail.denominator>tail.numerator*b**m:
            return k+1
    raise ArithmeticError

def power(n,q,delta,p0=F(1,2),tail=F(1,80)):
    """Probabilité de conclure dans le sens favorable. Rapport de nombres entiers."""
    p=(1+delta/q)/2
    assert 0<q<=1 and 0<=p<=1
    a,b=p.numerator,p.denominator
    nom=0
    for m,weight in enumerate(pmf(n,q.numerator,q.denominator)):
        k=cutoff(m,p0,tail)
        nom+=weight*sum(pmf(m,a,b)[k:])*b**(n-m)
    return float(F(nom,(q.denominator*b)**n))

def main():
    rows=[]
    for q,d in [(5,5),(10,5),(20,5),(20,0),(20,0.4),(100,2),(20,10)]:
        q=F(q,100);d=F(str(d))/100
        for n in (84,168):
            rows.append(dict(n=n,q=float(q),delta_A=float(d),delta_B=float(d+q/10),
                             p_gain_si_divergence=float((1+d/q)/2),
                             probabilite_positive_A=power(n,q,d),
                             probabilite_positive_B=power(n,q,d,F(9,20))))
    return dict(nature="Calculs analytiques sous hypothèses. Aucune donnée P3.",
        hypotheses="Indépendance entre unités et lois communes. Une divergence tranche toujours entre une bonne et une mauvaise classe. Pour B, changement évité à chaque divergence et reports identiques.",
        scenarios=rows,
        ancien_scenario_sens_favorable_A_exact=power(336,F(1,5),F(1,20),tail=F(1,40)),
        ecart_type_indicatif_A_delta_005_q_020={n:sqrt((.20-.05**2)/n) for n in (84,168)},
        borne_haute_zero_evenement_bilateral_95={n:1-.025**(1/n) for n in (12,24,48,84,168)},
        borne_haute_zero_evenement_unilateral_95={n:1-.05**(1/n) for n in (12,24,48,84,168)},
        effectif_min_zero_bilateral_95={str(x):ceil(log(.025)/log(1-x)) for x in (.02,.03)},
        p_min_signes_bilateral_6=2/64,
        neuf_gains_nets=9/168,huit_gains_nets=8/168,
        economie_dix_changements=1/168,exemple_risque={"S0":.51,"contraste_gratuit":.49,"contraste_payant":.59,"report":.25})

if __name__=="__main__":
    result=json.dumps(main(),indent=2,ensure_ascii=False)+"\n"
    if len(sys.argv)>1:
        with Path(sys.argv[1]).open('xb') as f:f.write(result.encode())
    else:print(result,end="")
