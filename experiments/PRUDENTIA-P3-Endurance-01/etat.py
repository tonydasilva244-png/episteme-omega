"""Point d'arrêt local hors ligne. Les réserves sont fournies par le relevé natif."""
from pathlib import Path
import json,time,os,datetime as dt,sys
D=Path(__file__).resolve().parent
START='2026-12-21T20:07:49.979466+01:00'
T0=636728090163600
END=1797887388
def now():return dt.datetime.now().astimezone().isoformat()
def atomic(f,b):
    p=D/f
    temp=p.with_name(p.name+'.nouveau')
    with temp.open('wb') as out:
        out.write(b if isinstance(b,bytes) else b.encode('utf8'));out.flush();os.fsync(out.fileno())
    os.replace(temp,p)
def dump(f,data):atomic(f,json.dumps(data,ensure_ascii=False,indent=2)+'\n')
def snap(q5,q7,reset,ok,cycle,info,suite):
    rows=[json.loads(s) for s in (D/'journal.jsonl').read_text(encoding="utf-8").splitlines()] if (D/'journal.jsonl').exists() else []
    t=time.monotonic_ns()
    rec=dict(cycle=cycle,debut=rows[-1]['fin'] if rows else START,fin=now(),monotone_ns=t,
        cumul_s=round((t-T0)/1e9,3),intervalle_s=round((t-(rows[-1]['monotone_ns'] if rows else T0))/1e9,3),
        restant_5h_pct=int(q5),restant_7j_pct=int(q7),fin_fenetre=int(reset),forfait_ordinaire_sans_credits=bool(int(ok)),
        jetons=dict(coordinateur='inconnu',superviseur='inconnu'),note=info,suite=suite)
    rows.append(rec)
    atomic('journal.jsonl',''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
    limit=dt.datetime.fromtimestamp(END).astimezone().isoformat()
    title=f"""# PRUDENTIA P3 · Endurance 01
Développement synthétique uniquement. Aucun gel ni campagne officielle.
Départ du chronométrage {START} · Romance Standard Time · monotone {T0} ns.
Premier relevé du compte Plus à 20 h 07 min 54 s, 87 % disponibles sur 5 h et 51 % sur 7 jours. Crédits 0. Fenêtre initiale jusqu’au {limit}.
Codex coordinateur · CLI local 0.179.0 · Python 3.14.7 · modèle précis et effort de cette session inconnus. Le journal indique le statut du superviseur.
Minimum hebdomadaire 25 %. Aucune attente de renouvellement. Arrêt sans reprise automatique. Temps d’attente et jetons par participant inconnus sauf mention explicite. Calculs détaillés dans les fiches de sortie.
Dernier point {rec['fin']} · durée cumulée {rec['cumul_s']} s · réserves 5 h et semaine {q5} % et {q7} %.

**{cycle}** — {info}

Suite proposée · {suite}
"""
    atomic('ETAT.md',title)
    print(cycle,rec['fin'],rec['cumul_s'],q5,q7,limit)
    if int(q7)<=25 or int(q5)<=0 or abs(int(reset)-END)>2 or time.time()>=min(END,int(reset)) or not int(ok):raise SystemExit('Arrêt de sécurité')
if __name__=='__main__':snap(*sys.argv[1:])
