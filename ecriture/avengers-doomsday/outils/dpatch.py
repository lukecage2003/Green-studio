p='/tmp/claude-0/s/561562004641/scratchpad/ed/dossier.py'; t=open(p).read()
def rp(a,b):
    global t
    assert t.count(a)==1,a[:60]; t=t.replace(a,b)
i=t.index('cuts=['); j=t.index("cutrows=''.join"); k=t.index('\n',j)
t=t[:i]+'''cuts=[
("Série 1","7 coupes","Peggy et Sue font les valises ; le début de Brooklyn ; Ramonda à Talokan ; trois échanges de coups dans la bataille ; trois attaques sur le toit ; les réactions pendant la liste ; deux répliques au Conseil.","≈ 4:30"),
("Série 2","15 coupes","Le Manoir X resserré ; les questions trop explicatives à Loki ; la scène New York / Terre-828 (doublon avec l'acte III) ; Walker contre Sam au Conseil (redit dans la cuisine) ; Talokan et la petite fille ; Atlanta ; Johnny / Joaquin et Ghost dans la cuisine ; plusieurs répliques et coups en trop.","5:55"),
("Série 3","Répliques secondaires","Pour garder la durée après la scène d'Owen : Deadpool (« Tu sais ce qui est drôle ? »), « Si vous nous mentez… », Ben / Scott, Joaquin « Présent », James et le type rouge, Shang-Chi qui dévie, Sam / Joaquin radio, Red Guardian « excellent dans le vide », la vague de Namor.","≈ 2:00"),
("Post-générique","Teasing resserré","La scène de T'Challa ramenée à l'essentiel : le vaisseau, le masque, deux répliques avec Shuri, son regard sur Owen, « Les coutures se voient ».","≈ 0:50"),
]
cutrows=''.join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>' for a,b,c,d in cuts)'''+t[k:]
rp("""("Victor von Doom","Terre-828","L'ami de Reed défiguré par l'accident. Ne cause pas les incursions : il attend la fin pour prendre le pouvoir des Beyonders.","Gagne. Seul maître de Battleworld."),""",
   """("Victor von Doom","Terre-828","L'ami de Reed défiguré par l'accident. Sa mère a été tuée comme sorcière par son village quand il avait sept ans ; il porte son fichu brûlé au poignet. A laissé mourir la Latvérie pour avoir une chance. Ne cause pas les incursions : il attend la fin pour prendre le pouvoir des Beyonders. Offre une place à Reed, Sue et Franklin, et laisse la vie à Reed pour payer sa dette. Son but : « un monde où ils n'auraient pas pu ».","Gagne. Seul maître de Battleworld, épuisé."),""")
rp("""("Owen Reece","Univers effacé","Le « point immobile ». Pleure Marsha. Doom lui promet de tout lui rendre.","Vivant sur Battleworld, endormi."),""",
   """("Owen Reece","Univers effacé","Le « point immobile ». Ce qu'il touche reste comme c'est : « je sais pas lâcher ». A lâché la main de Marsha une seule fois, à sa demande, et elle est devenue grise. Doom lui promet de la lui rendre. « Je lâcherai pas la sienne. »","Vivant sur Battleworld, endormi, la main serrée sur une main absente. La faille de Doom."),""")
rp("""("T'Challa (variant)","Un autre univers, où il a survécu","Arrive sur Battleworld dans son propre vaisseau, avec ses rescapés. Le stratège de la suite.","Vivant sur Battleworld."),""",
   """("T'Challa (variant)","L'univers du point bleu repéré par Shuri à l'acte III","Dans son monde, c'est Shuri qui est morte la première. Son vaisseau en vibranium a quitté sa Terre avant la fin et a dérivé jusqu'à Battleworld. Teasing : il remarque que Doom surveille Owen. Le stratège de la suite.","Vivant sur Battleworld."),""")
rp("""("Bruce Banner","Terre-616","Bracelet inhibiteur, dessine les gants de Doom, refuse de frapper Thor.","Sur Battleworld."),""",
   """("Bruce Banner","Terre-616","Bracelet inhibiteur. Dessine les gants de Doom pour qu'il reste un monde pour son fils. Confident d'Owen au château. Refuse de frapper Thor, retient la tour.","Sur Battleworld."),""")
rp("""("Dates","Le film couvre de 1943 (carton symbolique ; le MCU commence en réalité en mars 1942) à 2028.""","""("Dates","Le film couvre de 1943 (carton validé) à 2028.""")
rp("""("Thor","Garde un œil""","""("Thor","Monte la garde près de Loki entre ses apparitions (d'où sa chaise vide au Conseil). Garde un œil""")
rp("""("Stormbreaker","Laissée par Thor sur son siège. Ben la porte à l'arrivée."),""",
   """("Stormbreaker","Laissée par Thor sur son siège. Ben la porte à l'arrivée."),
("Chronologie de l'acte IV","Johnny part environ un mois avant son retour. La Terre des X-Men est détruite par Magneto ; trois jours plus tard, Johnny revient et les Beyonders arrivent. Après le contact à New York, il reste trois heures."),
("Doom, Steve et Owen","Doom tutoie Steve et vouvoie Owen. Il sait que Reed lui ment sur les trois passagers cachés, mais ne trouve jamais le Radeau."),""")
rp('''"Corrections de continuité : « douze personnes »''','''"Doom approfondi : la Terre-828 qu'il regarde mourir et le fichu de sa mère ; son offre à Reed et sa dette (« Nous sommes quittes ») ; la question des trois passagers ; son but, confié à Owen.",
"Owen approfondi : une scène au château avec Banner (le sablier, Marsha, « Il tient ses promesses ? »).",
"T'Challa : vient de l'univers du point bleu ; scène post-générique courte, en teasing.",
"Une trentaine d'incohérences corrigées (Otto qui « lâche », le Blackbird, Thor et la garde, la chronologie, les heures avant la fin, le tutoiement de Doom, le hangar et l'escalier, etc.).",
"Corrections de continuité : « douze personnes »''')
i=t.index('qs=['); j=t.index("qrows=''.join")
t=t[:i]+'''qs=[
("Durée","Environ 2 h 46, titre et générique compris. Validé."),
("1943","Gardé sur le carton de fin."),
("T'Challa","Univers choisi : celui du point bleu. Scène courte, en teasing."),
("Wanda","Son retour après Multiverse of Madness passe par VisionQuest. Le film ne l'explique pas à l'écran : c'est voulu."),
("Pour la suite","Accroches laissées ouvertes : qui soulèvera Stormbreaker ; Marsha, la promesse que Doom n'a pas tenue ; Wanda réveillée ; Strange, qui a menti ; T'Challa, qui a vu la faille de Doom."),
]
'''+t[j:]
rp('<div class="sub">Étape 9 : livrables</div>','<div class="sub">Étape 9 : livrables — dossier final</div>')
rp('''<div class="note"><b>Où on en est.</b> Le scénario final est joint à part. Toutes les coupes sont appliquées, la scène de Doc Ock est écrite et Franklin a 4 ans. Durée : environ <b>2 h 51</b>, générique de 8 min compris.</div>''',
   '''<div class="note"><b>Version finale.</b> Le scénario final est joint à part. Toutes les coupes sont appliquées, Doom et Owen sont approfondis, l'arrivée de T'Challa est un teasing court et les incohérences relevées sont corrigées. Durée mesurée : environ <b>2 h 46</b>, titre et générique compris. Aucune décision n'est en attente.</div>''')
rp('''<p>Toutes validées et appliquées. Aucune n'enlève un personnage ni une scène qui prépare autre chose. Les gains du tableau étaient mes estimations : mesuré après coup, l'ensemble fait gagner environ 4 min 30, car les passages coupés étaient plus courts sur la page que prévu.</p>''',
   '''<p>Toutes validées et appliquées. Aucune n'enlève un personnage ni une information nécessaire à l'intrigue.</p>''')
rp('''<table><tr><th>Partie</th><th>Scène</th><th>Ce qui part, ce qui reste</th><th>Gain estimé</th></tr>{cutrows}<tr><th colspan="3">Gain réel mesuré</th><th>≈ 4:30</th></tr></table>''',
   '''<table><tr><th>Série</th><th>Quoi</th><th>Détail</th><th>Gain</th></tr>{cutrows}</table>''')
rp('''<p>Ajouts de cette version : la scène de Doc Ock dans le prologue (environ 2 min 20) et Franklin à 4 ans.</p>''',
   '''<p>Ajouts depuis l'étape 8 : la scène de Doc Ock dans le prologue, Franklin à 4 ans, la profondeur de Doom, la scène d'Owen et Banner, l'arrivée de T'Challa.</p>''')
rp('<h2>7. Questions ouvertes</h2>','<h2>7. Décisions prises et accroches pour la suite</h2>')
open(p,'w').write(t); print('patched')
