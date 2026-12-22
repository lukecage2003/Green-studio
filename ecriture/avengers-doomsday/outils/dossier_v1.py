import json,re,os
os.chdir('/tmp/claude-0/s/561562004641/scratchpad/remix')
tim=json.load(open('timing.json'))
txt=open('full.txt').read().split('\n')
heads=[l for l in txt if re.match(r'^(INT\.|EXT\.|INT/EXT|SÉRIE DE PLANS|PROLOGUE$|PREMIER ACTE$|DEUXIÈME ACTE$|TROISIÈME ACTE$|QUATRIÈME ACTE$|SCÈNE POST)',l)]
assert len(heads)==len(tim),(len(heads),len(tim))
def mmss(x):
    s=round(x*60); return f"{s//60}:{s%60:02d}"
def esc(x): return x.replace('&','&amp;').replace('<','&lt;')
# timing table
acts=[];cur=None
for (h,(_,start,dur)) in zip(heads,tim):
    if h in('PROLOGUE','PREMIER ACTE','DEUXIÈME ACTE','TROISIÈME ACTE','QUATRIÈME ACTE') or h.startswith('SCÈNE POST'):
        cur=[h,[]]; acts.append(cur)
    else: cur[1].append((h,start-1,dur))
rows=[]; n=0; tot=0
summary=[]
for a,sc in acts:
    at=sum(d for _,_,d in sc)+0.06; tot+=at
    summary.append((a,at))
    rows.append(f'<tr class="act"><td colspan="4">{a} — {mmss(at)}</td></tr>')
    for h,st,d in sc:
        n+=1; rows.append(f'<tr><td>{n}</td><td>{esc(h)}</td><td>{mmss(st)}</td><td>{mmss(d)}</td></tr>')
film=tot
sumrows=''.join(f'<tr><td>{a.title() if not a.startswith("SCÈNE") else "Scène post-générique"}</td><td>{mmss(t)}</td></tr>' for a,t in summary)

cuts=[
("Acte I","Peggy et Sue font les valises","Scène entière. Peggy garde les archives et la cuisine, Sue garde le toit avec Johnny et l'appartement. On perd « On n'emporte que les gens ».","0:55"),
("Acte II","Steve, Bucky et James à Brooklyn","Le début (la boucherie Kowalski, le bras de métal, les voitures). On garde la demande de parrainage et les 43 taxis.","0:50"),
("Acte II","Shuri et Namor à Talokan","Le début (la mort de Ramonda). On garde le don du vibranium et « Un roi ne part pas ».","0:35"),
("Acte IV","La bataille de New York","Trois échanges de coups : la carte de Gambit sur Walker, Red Guardian contre Gambit, Diablo contre Bucky. Ces personnages gardent leurs autres moments (pont, église, toit).","1:20"),
("Acte IV","Le combat sur le toit (10 min 40)","Trois attaques sur Doom qui montrent la même chose (il est intouchable) : Magneto et le métal, Ghost, Walker et Red Guardian ensemble. On garde Namor, Shang-Chi, Yelena, Diablo, Bucky et Steve, Joaquin.","1:40"),
("Acte IV","La lecture de la liste dans le hangar","Les réactions entre les noms, resserrées. Tous les noms et la réplique de Walker restent.","0:45"),
("Acte III","Le Conseil (7 min)","Le passage technique « un moteur a besoin de quelque chose contre quoi pousser » et la blague « clé de contact ». L'idée du Radeau et des douze places reste entière.","0:40"),
]
cutrows=''.join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>' for a,b,c,d in cuts)

chars=[
# name, universe, role, fate
("Steve Rogers","Né sur la Terre-616, vit sur la Terre-828","Revenu en 1949 auprès de Peggy, caché depuis onze ans par le fil de Loki. Refuse sa place, donne son fil au Radeau, tient tête à Doom.","Meurt en dansant avec Peggy."),
("Peggy Carter","Branche de 1949, puis Terre-828","Femme de Steve. Accepte de donner le fil.","Meurt avec Steve."),
("James Rogers","Terre-828","Leur fils, 11 ans.","Meurt avec ses parents et Bucky."),
("Reed Richards","Terre-828","Celui qui voit venir la fin. Lance les trois équipes, construit le Radeau, comprend l'angle mort de Doom.","Survit (Radeau)."),
("Sue Storm","Terre-828","Reste avec Franklin, donne sa place à Bob.","Meurt."),
("Franklin Richards","Terre-828","4 ans, comme à la fin de First Steps. Regarde les étoiles en plein jour.","Meurt avec Sue."),
("Johnny Storm","Terre-828","Revient des Beyonders les cheveux blancs, avec ce qu'il a vu.","Survit."),
("Ben Grimm","Terre-828","Yancy Street, la casquette, porte Stormbreaker à l'arrivée.","Survit."),
("Victor von Doom","Terre-828","L'ami de Reed défiguré par l'accident. Ne cause pas les incursions : il attend la fin pour prendre le pouvoir des Beyonders.","Gagne. Seul maître de Battleworld."),
("Owen Reece","Univers effacé","Le « point immobile ». Pleure Marsha. Doom lui promet de tout lui rendre.","Vivant sur Battleworld, endormi."),
("Sam Wilson","Terre-616","Captain America. Commande, fait la liste des douze, se met en dernier.","Survit."),
("Bucky Barnes","Terre-616","Ancien député. Parrain de James. Reste.","Meurt dans la cuisine."),
("Thor","Terre-616","Rejoint Loki aux racines, y perd l'œil de Rocket et son bras droit. Refuse le marteau de l'indigne, Mjolnir revient à lui.","Meurt en tuant trois Beyonders."),
("Loki","Hors du temps","Tient l'arbre du temps. A caché les Rogers. Explique comment le fil se donne.","Vivant sur son trône. Sent mourir la branche de Thor."),
("Bob / Sentry","Terre-616","Reçoit la place de Sue, la rend pour suivre Thor.","Meurt dans le ciel, effacé."),
("Shuri","Terre-616","Construit la coque. Voit mourir deux Terres. Repère l'autre radeau.","Survit. Retrouve un T'Challa."),
("T'Challa (variant)","Un autre univers, où il a survécu","Arrive sur Battleworld dans son propre vaisseau, avec ses rescapés. Le stratège de la suite.","Vivant sur Battleworld."),
("Namor","Terre-616","Donne le vibranium, propose d'effacer la mémoire de Steve.","Meurt."),
("America Chavez","Terre-616","Formée à Kamar-Taj. Ouvre la porte du Radeau.","Survit."),
("Shang-Chi","Terre-616","Démasque Strange sur le toit.","Meurt."),
("Scott Lang","Terre-616","Régulateurs de la coque. Cassie lui refuse sa place.","Survit."),
("Cassie Lang","Terre-616","19 ans. « Je veux que quelqu'un, là-bas, sache comment je m'appelle. »","Meurt."),
("Joaquin Torres","Terre-616","Le Faucon. Détourne le regard de Doom.","Meurt."),
("Yelena, Walker, Red Guardian, Ghost","Terre-616","Les Thunderbolts / New Avengers. Le « sale boulot ».","Meurent."),
("Charles Xavier","Terre des X-Men","Échecs avec Erik. Tient America dans le néant.","Survit."),
("Cyclope","Terre des X-Men","Sur le Radeau, comme dans les comics.","Survit."),
("Forge","Terre des X-Men","A construit la bombe. Démonte la magie des sorcières.","Survit."),
("Magneto","Terre des X-Men","Détruit sa propre Terre, puis rejoint les autres.","Meurt."),
("Le Fauve, Gambit, Diablo, Mystique","Terre des X-Men","Évacuation (pont, église), diversion sur le toit, faux Reed.","Meurent."),
("Peter Parker (Tobey)","Terre de Peter","Refuse de sacrifier une vie. Retient un immeuble.","Meurt avec sa Terre (prologue)."),
("Otto Octavius","Terre de Peter","Guéri, ami de Peter. Construit une petite étoile pour écarter les deux Terres. Cette fois, il vérifie ses calculs.","Son étoile s'allume, trop tard. Meurt avec sa Terre."),
("Wolverine, Deadpool","Terre de Peter","Envoyés avec la bombe.","Meurent (prologue)."),
("Doctor Strange","Terre-616","Le sorcier masqué de Doom. Voit le Radeau partir et ment.","Sur Battleworld, avec Doom."),
("Clea","Dimension noire","Vient chercher Strange, sert Doom. Comprend le mensonge.","Sur Battleworld."),
("Les trois sorcières","Latvérie","Les cercles de runes.","Sur Battleworld."),
("Bruce Banner","Terre-616","Bracelet inhibiteur, dessine les gants de Doom, refuse de frapper Thor.","Sur Battleworld."),
("Wanda Maximoff","—","Prisonnière, source d'énergie des sorcières depuis l'acte II.","Se réveille sur Battleworld."),
("Odin, Frigga","Asgard","Vision aux racines, souvenir d'enfance.","—"),
]
charrows=''.join(f'<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td><td>{d}</td></tr>' for a,b,c,d in chars)

twelve=[("1","America Chavez","Survit"),("2","Reed Richards","Survit"),("3","Shuri","Survit"),("4","Forge","Survit"),("5","Ben Grimm","Survit"),("6","Sam Wilson","Survit"),("7","Thor","Laisse sa place, meurt"),("8","Cyclope","Survit"),("9","Charles Xavier","Survit"),("10","Scott Lang","Survit"),("11","Johnny Storm","Survit"),("12","Bob (place de Sue)","Laisse sa place, meurt")]
twrows=''.join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for a,b,c in twelve)

cont=[
("Dates","Le film couvre de 1943 (carton symbolique ; le MCU commence en réalité en mars 1942) à 2028. Steve rejoint Peggy en 1949. Loki installe les Rogers sur la Terre-828 il y a onze ans."),
("Âges","James : 11 ans. Franklin : 4 ans (son âge à la fin de First Steps). Cassie : 19 ans. L'accident de Reed et Victor : vingt ans avant le film."),
("Règle des semaines","L'autre Terre grandit dans le ciel pendant des semaines. Après le contact, il reste quelques heures (3 h 11 dans l'incursion vue du Wakanda)."),
("Règle du monde quantique","5 heures pour Scott, 5 ans dehors."),
("Le fil de Loki","Il rend invisible aux instruments et aux runes. Il ne se coupe pas : il se donne, une fois, à une seule chose. Il cache ce qui part, pas la porte. Après le don, tout le monde voit les Rogers."),
("Ce qui empêche Doom de voir le Radeau","1. Toutes les lumières de la tour. 2. Forge et Shuri éteignent les runes des sorcières. 3. Thor et Bob attirent son regard vers le ciel. 4. Le fil de Steve efface la trace du Radeau. 5. Strange voit la porte et ment. Doom ne découvre le Radeau qu'après le générique."),
("Thor","Garde un œil (il sacrifie l'œil de Rocket), perd le bras droit. Pas aveugle. Mjolnir prouve qu'on est digne, pas qui on est. Le marteau de Jane lui revient. Il ne remplace jamais Loki."),
("Banner","Bras guéri depuis She-Hulk. Après Spider-Man: Brand New Day, bracelet inhibiteur, bunker vide, lunettes sur la table. Humain au château, géant en armure sur le toit."),
("Wanda","Endormie et enchaînée au château dès l'acte II. Sa magie alimente les sorcières (« quelqu'un qui dort »). Se réveille après le générique."),
("Le Radeau","Jamais « l'Arche ». Douze places, héros seulement. Liste de Sam. Deux places laissées vides. Dix survivants."),
("Civils","Évacués dans des camps à New York, au Wakanda et à Talokan."),
("Stormbreaker","Laissée par Thor sur son siège. Ben la porte à l'arrivée."),
("Fin","Doom gagne. Personne ne survit sur Terre. Dernière image avant le générique : la danse dans la cuisine. Carton « 1943 — DÉBUT / 2028 — FIN ». Après le générique : Battleworld, le Radeau, Wanda, puis le vaisseau de T'Challa."),
]
controws=''.join(f'<tr><td><b>{a}</b></td><td>{b}</td></tr>' for a,b in cont)

changes=[
"Le vaisseau s'appelle « le Radeau », jamais « l'Arche ».",
"La liste des douze : America, Reed, Shuri, Forge, Ben, Sam, Thor, Cyclope, Charles, Scott, Johnny, Bob (place de Sue). Steve et Bucky refusent.",
"Le temps : des semaines pendant lesquelles l'autre Terre grandit, puis quelques heures après le contact.",
"Doom n'est pas responsable des incursions. Il attend la fin et prend le pouvoir des Beyonders grâce à Owen Reece. Il gagne.",
"L'équipe de Doom, révélée peu à peu : les trois sorcières, Strange masqué, Clea, Banner, Wanda prisonnière.",
"Thor : un œil et un bras sacrifiés aux racines ; le marteau de l'indigne ; sa mort avec Bob contre trois Beyonders (adaptation de Time Runs Out de Hickman).",
"Banner mis à jour : bras guéri, Spider-Man: Brand New Day, bracelet.",
"Wanda présente dès l'acte II, en accord avec VisionQuest.",
"Moments repris des comics : « Tout meurt », les Illuminati et l'effacement de mémoire proposé par Namor, Magneto qui détruit sa Terre, le Radeau avec Cyclope, l'homme molécule, Strange shérif de Doom, Battleworld.",
"Inspirations Secret Wars 1984 : la tour qu'Owen lâche et que Banner retient, la promesse « tout ce que vous désirez vous sera rendu », Marsha, le doute de Doom.",
"Prolongé à 2 h 45 : échecs de Charles et Erik, Reed et Victor vingt ans plus tôt, Sue et Johnny sur le toit, Yancy Street, Peggy et Sue, Thor et Loki enfants, Steve et Bucky à Brooklyn, l'incursion vue du Wakanda, Talokan, Scott et Cassie.",
"Steve au centre : le fil de Loki (de la question posée à Thor jusqu'au don dans le hangar), Doom qui ne le voit jamais, son dernier mot face à Doom.",
"Fin : le vaisseau de T'Challa arrive sur Battleworld, préparé par le signal de l'autre radeau à l'acte III.",
"Doc Ock : une vraie scène dans le prologue avec Peter, et son étoile qui s'allume trop tard.",
"Franklin a 4 ans, comme à la fin de First Steps.",
"Une vingtaine de répliques réécrites pour éviter les phrases déjà entendues. Les tics de didascalie allégés.",
"Corrections de continuité : « douze personnes » ; Doom ne pouvait pas savoir que Steve avait refusé une place ; Sam n'est plus sur le toit à la fin ; la mémoire de Peter rejouée par Charles est identique au prologue.",
]
chrows=''.join(f'<li>{c}</li>' for c in changes)

qs=[
("Durée","Environ 2 h 51 après les coupes et la scène de Doc Ock. Revenir à 2 h 45 demanderait une deuxième série de coupes, d'environ 6 min."),
("1943 / 1942","Le carton dit 1943, de façon symbolique. Le MCU commence en mars 1942. Garder 1943 ?"),
("Wanda","Sa mort dans Multiverse of Madness est contournée par VisionQuest, qui annonce son retour. Le film ne l'explique pas à l'écran : c'est voulu."),
("T'Challa","Quel univers exactement ? Le film dit seulement qu'il vient d'un monde où il a survécu et où Shuri est morte. À préciser dans la suite si tu veux."),
("Stormbreaker","Accroche pour la suite : qui la soulèvera ?"),
]
qrows=''.join(f'<tr><td><b>{a}</b></td><td>{b}</td></tr>' for a,b in qs)

css="""@page{size:A4;margin:16mm 15mm}body{font-family:Georgia,serif;font-size:10pt;color:#1a1a1a;line-height:1.4}
h1{font-size:22pt;margin:0 0 4px}h2{font-size:14pt;border-bottom:2px solid #222;padding-bottom:3px;margin-top:22px;page-break-after:avoid}
.sub{color:#555;margin-bottom:14px}table{border-collapse:collapse;width:100%;margin:6px 0 10px;page-break-inside:auto}
td,th{border:1px solid #bbb;padding:4px 6px;vertical-align:top;text-align:left;font-size:9pt}th{background:#eee}
tr{page-break-inside:avoid}tr.act td{background:#222;color:#fff;font-weight:bold}.note{background:#f4f1e8;border-left:4px solid #b08d3c;padding:8px 10px;margin:8px 0}
li{margin-bottom:4px}.pb{page-break-before:always}"""
html_=f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><style>{css}</style></head><body>
<h1>Avengers : Doomsday — ma version</h1><div class="sub">Étape 9 : livrables</div>
<div class="note"><b>Où on en est.</b> Le scénario final est joint à part. Toutes les coupes sont appliquées, la scène de Doc Ock est écrite et Franklin a 4 ans. Durée : environ <b>2 h 51</b>, générique de 8 min compris.</div>
<h2>1. Coupes appliquées</h2>
<p>Toutes validées et appliquées. Aucune n'enlève un personnage ni une scène qui prépare autre chose. Les gains du tableau étaient mes estimations : mesuré après coup, l'ensemble fait gagner environ 4 min 30, car les passages coupés étaient plus courts sur la page que prévu.</p>
<table><tr><th>Partie</th><th>Scène</th><th>Ce qui part, ce qui reste</th><th>Gain estimé</th></tr>{cutrows}<tr><th colspan="3">Gain réel mesuré</th><th>≈ 4:30</th></tr></table>
<p>Ajouts de cette version : la scène de Doc Ock dans le prologue (environ 2 min 20) et Franklin à 4 ans.</p>
<h2>2. Minutage</h2>
<p>Mesuré en format standard (1 page ≈ 1 minute). À la durée des scènes s'ajoutent le titre (1 min) et le générique (8 min).</p>
<table><tr><th>Partie</th><th>Durée</th></tr>{sumrows}<tr><td>Titre + générique</td><td>9:00</td></tr><tr><th>Total</th><th>{mmss(film+9)}</th></tr></table>
<h3>Scène par scène</h3>
<table><tr><th>#</th><th>Scène</th><th>Début</th><th>Durée</th></tr>{''.join(rows)}</table>
<h2 class="pb">3. Personnages</h2>
<table><tr><th>Personnage</th><th>Univers</th><th>Rôle</th><th>À la fin</th></tr>{charrows}</table>
<h2>4. Les douze places du Radeau</h2>
<p>Liste écrite par Sam, lue dans le hangar, son nom en dernier. Sue a donné sa place à Bob. Steve et Bucky ont refusé.</p>
<table><tr><th>#</th><th>Place</th><th>Sort</th></tr>{twrows}</table>
<p><b>Dix survivants :</b> America, Reed, Shuri, Forge, Ben, Sam, Cyclope, Charles, Scott, Johnny. Deux sièges restent vides, Stormbreaker attachée sur celui de Thor.</p>
<h2>5. Fiche de continuité</h2>
<table>{controws}</table>
<h2>6. Liste des changements</h2>
<p>Par rapport à ton texte de départ, validés étape par étape :</p><ul>{chrows}</ul>
<h2>7. Questions ouvertes</h2>
<table>{qrows}</table>
</body></html>"""
open('dossier9.html','w').write(html_)
print('film', mmss(film), 'total', mmss(film+9))
