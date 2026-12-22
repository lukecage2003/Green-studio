import json,sys,os
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D)
from plan_data import ACTS,S
from seq_data import Q
T=json.load(open(os.path.join(D,'..','sw_timing.json')))
sc=[(h,du) for h,st,du in T if h.startswith(('INT','EXT','SÉRIE'))]
assert len(sc)==len(S)==97,(len(sc),len(S))
OUT=sys.argv[1]
fmt=lambda x: f"{x:.1f}".replace('.',',')
CSS_P='''@page{size:A4;margin:14mm 13mm}body{font-family:Georgia,serif;font-size:9.6pt;color:#1a1a1a;line-height:1.38}
h1{font-size:21pt;margin:0 0 4px}h2{font-size:13.5pt;border-bottom:2px solid #222;padding-bottom:3px;margin-top:16px;page-break-after:avoid}
.sub{color:#555;margin-bottom:10px}.dur{float:right;font-size:10pt;color:#555;font-weight:normal}.summ{font-style:italic;color:#333;margin:4px 0 6px}
table{border-collapse:collapse;width:100%;margin:4px 0 10px}td,th{border:1px solid #bbb;padding:4px 5px;vertical-align:top;text-align:left;font-size:8.7pt}th{background:#eee}
tr{page-break-inside:avoid}.num{text-align:center}.note{background:#f4f1e8;border-left:4px solid #b08d3c;padding:8px 10px;margin:8px 0}.pb{page-break-before:always}'''
# ---- regroupement par acte
total=sum(du for h,st,du in T)
MK=[du for h,st,du in T if not h.startswith(('INT','EXT','SÉRIE'))]
assert len(MK)==6
acts=[];i=0
for ai,(title,summ,n) in enumerate(ACTS):
    rows=[(i+k+1,sc[i+k][0],sc[i+k][1])+S[i+k] for k in range(n)]; i+=n
    acts.append((title,summ,rows,MK[ai]))
ov=''.join(f'<tr><td>{t}</td><td>{s}</td><td class="num">{len(r)}</td><td class="num">{fmt(sum(x[2] for x in r)+mk)}</td></tr>' for t,s,r,mk in acts)
checks=[
("Doom ne découvre jamais le Radeau","Sc. 1 : Strange cache la lumière. Sc. 13 : Wanda voit la vérité et se tait. Sc. 33 : Reed dit que la lumière, c'était lui. Sc. 59 et 62 : les Gobelins ne voient ni les morts ni le Radeau, que Clea garde caché. Sc. 61 : Bob meurt sans répondre à « Qui d'autre ? ». Sc. 92 : Reed ne le dira jamais."),
("Les morts ne parlent pas","Ils regardent. Deux exceptions, toujours par la bouche de T'Challa : la Shuri morte (sc. 43) et la mère de Victor (sc. 35 et 76). Les jumeaux de Wanda ne sont pas des morts : ils sont faits de sa magie (sc. 41)."),
("T'Challa","Reconnu par Reed (sc. 2-3). Son origine : la même Terre que Reed, le Wakanda caché, l'université, la sortie trop tardive (sc. 21). Reconnu par Doom, il finit son plan et meurt (sc. 76 à 85). Il conduit les morts (sc. 87)."),
("Reed contre Doom","Le mensonge (13), la craie (14-15), la tentation (31), Strange (33), le tableau (73), la question (76), le visage (82-84), le secret (92)."),
("Les Young Avengers","Graines (4, 5, 7), réveil (37-39), le toit (42), le plan (47), l'entrée (58), l'assaut (60), Wanda et Billy (65), le nom (90)."),
("Bob","Retrouvé (27), accord avec le Néant (44), choix (47), départ (50), combat et mort (51-61), parmi les morts (87), son nom sur la liste et sur la colline (90-91)."),
("Mjolnir","Planté dans le palais dès la scène 1 ; Doom passe à côté chaque jour. Sam le soulève (70). Loki le lui laisse (86)."),
("L'arbre de Thor","Planté (2), il grandit (11) et attire les statues (46), Doom le voit (48), Ben le protège (62), Loki descend par le dernier bourgeon (86), Ben en plante une pousse (90)."),
("Le visage de Doom","Le visage de Tony Stark, porté par les nanites (10, 61). Reed les détache ; le souvenir de la mère, passé par T'Challa, rend à Victor son visage (82-84)."),
("Tout meurt / Tout vit","Première réplique de Doomsday : Reed, « Tout meurt. » Dernière réplique de Secret Wars : Victor, « Tout vit. » (sc. 95)."),
("Le mot interdit","Le vaisseau s'appelle toujours « le Radeau »."),
]
ck=''.join(f'<tr><td><b>{a}</b></td><td>{b}</td></tr>' for a,b in checks)
body=''
for t,s,r,mk in acts:
    rr=''.join(f'<tr><td class="num">{n}</td><td><b>{h}</b><br>{w}</td><td>{who}</td><td>{why}</td><td class="num">{fmt(d)}</td></tr>' for n,h,d,w,who,why in r)
    body+=f'<h2 class="pb">{t} <span class="dur">{fmt(sum(x[2] for x in r)+mk)} min</span></h2><p class="summ">{s}</p><table><tr><th style="width:4%">#</th><th style="width:54%">Scène</th><th style="width:15%">Qui</th><th style="width:21%">À quoi elle sert</th><th style="width:6%">Min.</th></tr>{rr}</table>'
plan=f'''<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Avengers : Secret Wars — plan scène par scène (v9)</title><style>{CSS_P}</style></head><body>
<h1>Avengers : Secret Wars — plan scène par scène (v9)</h1>
<div class="sub">Mis à jour sur le scénario v4 · 97 scènes · cinq actes et une scène post-générique · film {fmt(total)} min, soit 2 h 50 avec le titre et le générique</div>
<div class="note"><b>Statut.</b> Ce plan suit désormais le scénario écrit (v4), scène pour scène, avec les minutages mesurés sur le PDF. Il intègre les Young Avengers (décision 27), la mort de T'Challa (décision 28), son origine sur la Terre de Reed (décision 29) et la passe d'enrichissement (décision 30). Toutes les décisions de l'auteur viennent de la roadmap v17.</div>
<h2>Vue d'ensemble</h2>
<table><tr><th style="width:20%">Acte</th><th>Ce qui s'y passe</th><th style="width:9%">Scènes</th><th style="width:9%">Min.</th></tr>{ov}
<tr><td colspan="2"><b>Film</b></td><td class="num"><b>97</b></td><td class="num"><b>{fmt(total)}</b></td></tr>
<tr><td colspan="3">Titre et générique</td><td class="num">9</td></tr>
<tr><td colspan="3"><b>Total</b></td><td class="num"><b>{fmt(total+9)} (2 h 50)</b></td></tr></table>
<h2>Les fils tenus</h2><table><tr><th style="width:22%">Fil</th><th>Où il est tenu</th></tr>{ck}</table>
{body}
<p style="color:#666;font-size:8.5pt;margin-top:14px">Texte de démonstration écrit à titre personnel, sans but commercial. Les personnages et l'univers Marvel appartiennent à leurs ayants droit.</p>
</body></html>'''
open(os.path.join(OUT,'sw_plan.html'),'w').write(plan)
# ---- séquencier
CSS_S='''@page{size:A4;margin:15mm 14mm}body{font-family:Georgia,serif;font-size:10pt;color:#1a1a1a;line-height:1.42}
h1{font-size:22pt;margin:0 0 4px}h2{font-size:14pt;border-bottom:2px solid #222;padding-bottom:3px;margin-top:14px;page-break-after:avoid}
.sub{color:#555;margin-bottom:10px}.dur{float:right;font-size:10pt;color:#555;font-weight:normal}.summ{font-style:italic;color:#333;margin:4px 0 10px}
.sq{page-break-inside:avoid;margin:0 0 11px;border-left:3px solid #b08d3c;padding:2px 0 2px 10px}.hd{font-weight:bold;font-size:10.5pt}.n{display:inline-block;min-width:22px;color:#b08d3c}
.mn{float:right;font-weight:normal;color:#666;font-size:9pt}.who{color:#666;font-size:8.8pt;margin:1px 0 3px 22px}ol{margin:3px 0 4px 0;padding-left:40px}li{margin:1px 0}
.ch{font-size:9.2pt;color:#333;margin-left:22px}.note{background:#f4f1e8;border-left:4px solid #b08d3c;padding:8px 10px;margin:8px 0}.pb{page-break-before:always}'''
bounds=[];i=0
for ai,(t,s,n) in enumerate(ACTS): bounds.append((i+1,i+n,t,s,MK[ai])); i+=n
assert Q[0][0]==1 and Q[-1][1]==97
for a,b in zip(Q,Q[1:]): assert a[1]+1==b[0],(a[2],b[2])
body='';k=0;cur=None
for a,b,title,beats,change in Q:
    act=[x for x in bounds if x[0]<=a<=x[1]][0]
    assert act[0]<=b<=act[1],title
    if act!=cur:
        cur=act; m=sum(sc[j-1][1] for j in range(act[0],act[1]+1))+act[4]
        body+=f'<h2 class="pb">{act[2]} <span class="dur">{fmt(m)} min</span></h2><p class="summ">{act[3]}</p>'
    k+=1; d=sum(sc[j-1][1] for j in range(a,b+1))
    who=', '.join(dict.fromkeys(x.strip() for j in range(a,b+1) for x in S[j-1][1].split(',')))
    rng=f'sc. {a}' if a==b else (f'sc. {a} et {b}' if b==a+1 else f'sc. {a} à {b}')
    li=''.join(f'<li>{x}</li>' for x in beats)
    body+=f'<div class="sq"><div class="hd"><span class="n">{k}</span> {title} <span style="font-weight:normal;color:#666">({rng})</span><span class="mn">{fmt(d)} min</span></div><div class="who">{who}</div><ol>{li}</ol><div class="ch"><b>Ce qui change :</b> {change}</div></div>'
seq=f'''<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Avengers : Secret Wars — séquencier (v3)</title><style>{CSS_S}</style></head><body>
<h1>Avengers : Secret Wars — séquencier (v3)</h1>
<div class="sub">Mis à jour sur le scénario v4 · {k} séquences, 97 scènes · film {fmt(total)} min, soit 2 h 50 avec le titre et le générique</div>
<div class="note"><b>Statut.</b> Le séquencier regroupe les 97 scènes du plan v9 en {k} séquences et donne pour chacune les temps forts, tels qu'ils sont écrits dans le scénario v4. Les numéros de scène renvoient au plan. Chaque fiche finit par ce qui a changé à la fin de la séquence.</div>
{body}
<p style="color:#666;font-size:8.5pt;margin-top:14px">Texte de démonstration écrit à titre personnel, sans but commercial. Les personnages et l'univers Marvel appartiennent à leurs ayants droit.</p>
</body></html>'''
open(os.path.join(OUT,'sw_seq.html'),'w').write(seq)
print('plan',len(S),fmt(total),'seq',k)
