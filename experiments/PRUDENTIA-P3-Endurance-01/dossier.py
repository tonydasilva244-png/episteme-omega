"""Édition locale et inventaire à partir des traces uniquement. Aucune simulation."""
import json,re,sys,zipfile,html,os
from etat import D,atomic,dump,T0,START
from tables import check
from VERIFIER import sha,get,verifier
ZIP='PRUDENTIA-P3-Endurance-01.zip'
def inventaire():
    runs={}
    for code,cmd in [('C01','controles.py'),('C02','evaluation.py'),('C03','laboratoire.py'),('C04','antecedent.py'),
         *(('C05'+s,'stress.py '+s) for s in 'abcd'),*(('C06'+s,'dependance.py '+s) for s in 'abcde'),
         ('C07','series7.py'),('C08','series7.py'),('C09','series9.py')]:
        root=D/code
        pl=get(root/'plan.json') if (root/'plan.json').exists() else {}
        end=get(D/'C01.json') if code=='C01' else (get(root/'fin.json') if code!='C07' else {})
        source=(root/'sources').glob('*') if code!='C01' else [D/i for i in ['controles.py','etat.py','noyau.py','F01.md']]
        runs[code]=dict(commande_historique='python -B -X utf8 '+cmd,graines=pl.get('graines',end.get('graines',[])),
            mesures={k:end[k] for k in ('n','debut','fin','mur_s','cpu_s','cpu_eval_s','canal_s','sha_traces') if k in end},
            sources={p.relative_to(D).as_posix():sha(p) for p in sorted(source) if p.is_file()},
            statut='échec de contrôle, exclu' if code=='C07' else 'développement exploratoire')
        if code=='C07':runs[code].update(debut=pl['debut'],progression=get(root/'progression.json'))
    measures={k:get(D/(k+'.json')) for k in ['diagnostic7','temps_lecture','temps_bilan']}
    info=dict(projet='PRUDENTIA P3 · Endurance 01',python=sys.version.split()[0],codex_cli='0.179.0',modele='inconnu',
            effort='inconnu',participants=['Codex','Superviseur Ω distinct'],plateforme='Windows, UTC+01:00',
            archives=get(D/'origines.json'),series=runs,autres_mesures={k:{i:v for i,v in m.items() if i in ('debut','fin','mur_s','cpu_s')} for k,m in measures.items()},
            tests={'tests9.py':25,'tables.py':275,'VERIFIER.py --recalcul':9},budget_api_usd=0)
    dump('MANIFESTE.json',info)
    hist=[json.loads(i) for i in (D/'journal.jsonl').read_text(encoding='utf8').splitlines()]
    assert all(r['forfait_ordinaire_sans_credits'] and r['restant_7j_pct']>25 and r['restant_5h_pct']>0 for r in hist)
    assert all(i['fin']==j['debut'] and i['monotone_ns']<j['monotone_ns'] for i,j in zip(hist,hist[1:]))
    last=hist[-1];q=last['restant_5h_pct'];w=last['restant_7j_pct']
    total=sum(x['mesures'].get('mur_s',0) for x in runs.values())
    annex=sum(m['mur_s'] for m in measures.values())
    dt=(last['monotone_ns']-T0)/1e9
    table=['| Série | Graines | Temps mural interne (s) | CPU évaluateur ou processus (s) |','|---|---|---:|---:|']
    for k,item in runs.items():
        m=item['mesures'];seeds=item['graines']
        table.append('| '+k+' | '+(f'{min(seeds)} à {max(seeds)}' if seeds else 'déterministe')+' | '+(f"{m['mur_s']:.3f}" if m else 'inconnu')+' | '+(f"{m.get('cpu_s',m.get('cpu_eval_s')):.3f}" if m else 'inconnu')+' |')
    doc=f"""# Bilan d’endurance · 21 décembre 2026

**{int(dt//60)} min {dt%60:06.3f} s de durée murale vérifiable** entre le départ et le dernier point du journal. Horloge locale UTC+01:00, début {START}, dernier repère {last['fin']}. Horloge monotone de {T0} à {last['monotone_ns']} ns. La confection finale du ZIP et la remise ne sont pas incluses. Cette mesure est une borne inférieure.

| Réserves disponibles | 5 heures | 7 jours |
|---|---:|---:|
| Premier relevé à 20 h 07 min 54 s | 87 % | 51 % |
| Dernier point archivé | {q} % | {w} % |
| Diminution observée en points | {87-q} | {51-w} |

Le premier relevé figure dans ETAT.md. Le premier point atomique du journal lui succède à 20 h 08 min 28 s. {len(hist)} points successifs. Les réserves sont les compléments des proportions consommées indiquées par le compte. Valeurs partagées et arrondies. Aucune attribution de ces écarts à un participant. Les indicateurs ne sont pas surveillés en continu. Pas de test de fenêtre pleine. Butée de départ 22 h 09 min 48 s. Aucune attente de recharge.

Le mandat temporaire levait le plancher des cinq heures pour cette seule session. Le minimum hebdomadaire de 25 % a été respecté à tous les relevés. Forfait Plus ordinaire, solde de crédits nul et recharge automatique observée désactivée. Aucun achat ni appel API facturé engagé par le laboratoire. Dépense supplémentaire engagée 0 $. Aucune modification durable des protections.

## Temps mesurés

{chr(10).join(table)}

Somme des temps muraux internes des séries terminées, **{total:.3f} s**. Diagnostic de C07 et lectures de synthèse mesurés séparément, {annex:.3f} s. Dernier passage des 25 tests, 1,546 s. Reconstitution de neuf fichiers, 14,368 s. Ces durées sont déjà dans la durée murale de la session. Le processeur du décideur et le canal se recouvrent en partie avec l’évaluation. Les mesures par bras sont disponibles dans les fin.json lorsque relevées. Aucun total CPU exhaustif. C07 a écrit 43 200 lignes avant l’échec du contrôle, sans enregistrement de durée finale.

Codex local, CLI observé 0.179.0, Python {sys.version.split()[0]}. Superviseur Ω en contexte distinct via collaboration native, objection initiale et cinq avis complémentaires. Pas de réactivation du transport historique. Activité simultanée possible. Durée d’activité propre à chaque participant, attente cumulée, jetons par participant, modèle précis et effort de cette session restent inconnus. Le temps mural restant ne mesure donc ni l’attente ni la réflexion.

## Arrêt

{last['note']}

Le journal.jsonl décrit les opérations, incidents, suites, réserves et durées d’intervalle. Les fiches, décisions et résultats sont reliés par identifiants de série. Les fichiers d’état ont été remplacés atomiquement, chacun séparément. Le manifeste rend les instantanés localisables. Aucun essai officiel, transfert ni intégration.
"""
    atomic('ENDURANCE.md',doc)
def page():
    buf=[];nav=[];count=0
    def fmt(x):return re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',html.escape(x))
    for file in ('RAPPORT.md','ENDURANCE.md','AJOUT_CODEX_OMEGA.md'):
        for block in (D/file).read_text(encoding='utf8').strip().split('\n\n'):
            if block.startswith('|'):
                s=['<div class="scroll"><table>']
                for i,line in enumerate(block.splitlines()):
                    if i==1:continue
                    cells=line.strip('|').split('|')
                    s.append('<tr>'+''.join(('<th>'+fmt(v.strip())+'</th>') if i==0 or j==0 else '<td>'+fmt(v.strip())+'</td>' for j,v in enumerate(cells))+'</tr>')
                buf.extend(s+['</table></div>'])
            elif block.startswith('- ') or block.startswith('1. '):
                t='ol' if block.startswith('1.') else 'ul'
                buf.append('<'+t+'>'+''.join('<li>'+fmt(x.split(' ',1)[1])+'</li>' for x in block.splitlines())+'</'+t+'>')
            else:
                for line in block.splitlines():
                    if line.startswith('#'):
                        h,txt=line.split(' ',1);count+=1;n=len(h)
                        if (n==2 and file=='RAPPORT.md') or (n==1 and file!='RAPPORT.md'):nav.append(f'<a href="#s{count}">{fmt(txt)}</a>')
                        if n==1 and file=='RAPPORT.md':continue
                        n=max(n,2)
                        buf.append(f'<h{n} id="s{count}">{fmt(txt)}</h{n}>')
                    else:buf.append('<p>'+fmt(line)+'</p>')
    htmlpage="""<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>PRUDENTIA P3 · Endurance 01</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#142e37;background:#faf9f5;font:17px/1.6 "Segoe UI",sans-serif}header{background:#11343e;color:white;padding:42px max(5%,(100vw - 1200px)/2)}small{font:bold 12px monospace;letter-spacing:2px;color:#99e5d3}h1{font:normal clamp(40px,6vw,74px)/1.1 Georgia;margin:17px 0 25px}.cards{display:flex;flex-wrap:wrap;gap:14px}.cards div{min-width:190px;flex:1;padding:12px 0;border-top:1px solid #609a97;font-size:15px}.cards b{font:32px Georgia;display:block;color:#c5f7df}main{max-width:1260px;margin:auto;padding:20px;display:grid;grid-template-columns:230px minmax(0,1fr);gap:4%}nav{font-size:14px;align-self:start;position:sticky;top:15px;max-height:92vh;overflow:auto}a{display:block;color:#17675e;text-decoration:none;padding:7px 4px;border-bottom:1px solid #d5ddd9}a:hover{text-decoration:underline}article{min-width:0}h2{font:normal 33px/1.18 Georgia;border-top:1px solid #adc8be;margin-top:45px;padding-top:18px;scroll-margin-top:12px}h2:first-child{margin-top:0;border:0}h3,strong{color:#086257}li{margin:10px 0}.scroll{overflow-x:auto}table{border-collapse:collapse;font:14px/1.34 "Segoe UI",sans-serif;width:100%;font-variant-numeric:tabular-nums}td,th{padding:10px 7px;text-align:right;border-bottom:1px solid #b9d1c9}th:first-child{text-align:left}tr:nth-child(even){background:#e8f1ed}tr:first-child{background:#153942;color:white}td{white-space:nowrap}tr:hover td{background:#d4ede2}
@media(max-width:850px){main{display:block}nav{position:static;max-height:none;margin-bottom:28px}body{font-size:16px}}@media print{body{font-size:11pt;background:white}main{display:block;padding:0}nav{display:none}header{color:#11343e;background:white;padding:0}.cards b,small{color:#11343e}table{font-size:8pt}td,th{padding:4px}tr:first-child{color:#11343e}h2,h3{break-after:avoid}.scroll{overflow:visible;break-inside:avoid}h2{font-size:19pt}}
</style>
<header><small>EPISTEME Ω &nbsp; / &nbsp; RECHERCHE COGNITIVE &nbsp; / &nbsp; 21.12.2026</small><h1>PRUDENTIA P3<br>Endurance 01</h1>
<div class="cards"><div><b>543 / 543</b>Erreurs corrigées sous borne fiable</div><div><b>0 / 897</b>Justes dégradées sous cette borne</div><div><b>68 pour 68</b>Succès et pertes sur attestations trompeuses</div></div></header>"""
    atomic('PRUDENTIA_Endurance_01.html',htmlpage+'<main><nav>'+''.join(nav)+'</nav><article>'+''.join(buf)+'</article></main></html>')
def pack():
    files=sorted(p for p in D.rglob('*') if p.is_file() and p.relative_to(D).as_posix() not in {ZIP,ZIP+'.sha256','SHA256SUMS.txt'})
    assert not any(p.suffix in ('.tmp','.nouveau','.pyc') for p in files)
    atomic('SHA256SUMS.txt',''.join(sha(p)+'  '+p.relative_to(D).as_posix()+'\n' for p in files))
    verifier()
    files.append(D/'SHA256SUMS.txt')
    zpath=D/(ZIP+'.nouveau')
    with zipfile.ZipFile(zpath,'x',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for p in files:z.write(p,D.name+'/'+p.relative_to(D).as_posix())
    with zipfile.ZipFile(zpath) as z:
        assert len(z.namelist())==len(files) and z.testzip() is None
        for p in files:assert z.read(D.name+'/'+p.relative_to(D).as_posix())==p.read_bytes()
    os.replace(zpath,D/ZIP)
    atomic(ZIP+'.sha256',sha(D/ZIP)+'  '+ZIP+'\n')
    print(len(files),'fichiers ZIP intègres', (D/ZIP).stat().st_size,sha(D/ZIP))
if __name__=='__main__':
    check();inventaire();page()
    if sys.argv[1:]==['--livrer']:pack()
