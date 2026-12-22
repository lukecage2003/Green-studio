import json,re,os
os.chdir('/tmp/claude-0/s/561562004641/scratchpad/remix')
tim=json.load(open('timing.json'))
txt=open('full.txt').read().split('\n')
heads=[l for l in txt if re.match(r'^(INT\.|EXT\.|INT/EXT|SÉRIE DE PLANS|PROLOGUE$|PREMIER ACTE$|DEUXIÈME ACTE$|TROISIÈME ACTE$|QUATRIÈME ACTE$|CINQUIÈME ACTE$|SCÈNE POST)',l)]
assert len(heads)==len(tim),(len(heads),len(tim))
def mmss(x):
    s=round(x*60); return f"{s//60}:{s%60:02d}"
def esc(x): return x.replace('&','&amp;').replace('<','&lt;')
# timing table
acts=[];cur=None
for (h,(_,start,dur)) in zip(heads,tim):
    if h in('PROLOGUE','PREMIER ACTE','DEUXIÈME ACTE','TROISIÈME ACTE','QUATRIÈME ACTE','CINQUIÈME ACTE') or h.startswith('SCÈNE POST'):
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

moments=[
("Prologue","Peter retient un immeuble sur son dos, une épaule brisée, au-dessus d'une petite fille.","« Hé. Tu aimes les araignées ? » « Moi non plus. On va s'entendre. »","On s'attache en dix minutes à celui que les héros sont venus tuer. Au Cérébro, sa lumière reste allumée une seconde de plus que les autres. Charles rejoue ce moment à Steve à l'acte IV."),
("Prologue","Peter, à bout de forces, face à Wolverine et Deadpool.","« Mon oncle m'a dit qu'avec un grand pouvoir venaient de grandes responsabilités. Il a jamais précisé envers qui. Alors c'est envers tout le monde. Vous aussi. »","La phrase la plus connue de Spider-Man, complétée d'une façon qu'on n'a jamais entendue."),
("Prologue","Magneto se réveille dans le cratère.","« Nous avons gagné, Charles. » « Non, Erik. Nous avons survécu. »","Repris à l'acte IV, juste avant que Magneto détruise sa propre Terre."),
("Acte I","Le flash-back de l'accident, puis l'hôpital.","« Je ne te pardonnerai jamais d'avoir eu raison, Reed. »","Toute la relation Reed–Doom tient dans cette phrase."),
("Acte I","Loki à la porte de 1951.","« Comment s'appelle-t-il ? » « James. » « Évidemment. » / « Parce que tu as rendu les pierres. Personne ne rend jamais rien. »","Ça se referme à l'acte II : quand Steve veut rendre le fil, Loki répond « Personne ne m'a jamais rendu un cadeau »."),
("Acte II","Bucky revoit Steve, qu'il croyait mort.","« Mon fils s'appelle James. »","Une seule phrase, et Bucky ne peut pas répondre."),
("Acte II","Peggy découvre sa tombe dans ce monde.","« Moi, j'ai une femme qui tape son nom sur un ordinateur à minuit parce qu'elle a peur. Je garde la mienne. »","Le film répond à « Lequel est le vrai Steve ? » sans rien expliquer."),
("Acte II","Thor donne son œil et son bras ; Odin apparaît.","« J'ai donné un œil pour savoir. Tu as donné le tien pour les autres. » / « Sauve ceux que tu peux. Et apprends le nom des autres. »","Ça se referme deux fois : Thor qui donne son nom à Bob (« Robert. Ils le connaîtront. ») et la scène des noms dans le Radeau."),
("Acte III","Le Conseil.","Steve : « Une option, c'est une excuse qui attend son jour. » / Reed : « Noé avait une promesse : la terre reviendrait. Nous, on construit le bateau sans. »","Le dilemme du film, en deux phrases qu'on peut citer."),
("Acte III","Cassie refuse la place de son père.","« Je veux que quelqu'un, là-bas, sache comment je m'appelle. »","Ça se referme dans le Radeau : Scott est le premier à dire un nom, et c'est le sien."),
("Actes III-IV","Johnny voit les Beyonders effacer les Célestes, puis le Tribunal Vivant et Éternité.","Le Tribunal : « Je juge tout ce qui existe. Qui vous juge, vous ? » / Johnny : « Même toi. » / Doom : « Il n'y a plus rien au-dessus de nous. » Banner : « Au-dessus de qui ? »","Comme dans les comics : les dieux de Marvel meurent sans que leurs bourreaux s'arrêtent. Ça prépare la phrase de Johnny : « Les dieux, ça veut quelque chose. »"),
("Acte IV","La citerne au-dessus de la foule.","Pendant dix secondes, les deux équipes sauvent les mêmes gens. « On reprend ? » « On reprend. » Mais plus lentement.","La guerre entre héros s'arrête sans un discours."),
("Acte IV","L'arc-en-ciel de Thor entre les deux Terres.","Diablo : « Après le déluge, il y a eu un arc dans le ciel. Une promesse : plus jamais. Cette fois, c'est un homme qui la tient à bout de bras. »","Une image biblique sur un plan spectaculaire, sans jamais insister."),
("Acte IV","Magneto, seul entre les deux ciels, dit le Kaddish pour sa propre Terre avant de la détruire, puis Steve le retrouve sur un toit.","« Pour dire le Kaddish, il faut être dix. Ce jour-là, il ne restait personne pour le dire. » / « Celui qui fait la paix dans les hauteurs… qu'Il la fasse sur nous. » / « Pas une de plus. » / « Vous allez me dire que j'ai fait le bon choix. » « Non. Je vais juste rester là. »","Le moment le plus dur du film, suivi du plus simple. Magneto ne parle pas de politique : il revient à la grille d'Auschwitz et dit la prière des morts qu'on n'a jamais dite pour sa mère, pour des milliards de gens qui n'auront personne pour la dire. Il est lui-même « dans les hauteurs », et c'est lui qui va faire la paix."),
("Acte V","Johnny revient des Beyonders, les cheveux blancs.","« Ce n'était pas un message, Reed. C'était un inventaire. Ils ne nous détestent pas. Ils rangent. »","La menace est encore plus effrayante parce qu'elle est indifférente."),
("Acte V","Sam lit sa liste ; Sue reste avec Franklin.","« Et le dernier nom, c'est le mien. » / « Je sais quel âge il a. Je l'ai porté. »","Les choix du film ont un prix, et on le voit sur des visages."),
("Acte V","Steve donne le fil au Radeau.","James : « Papa. J'ai froid. » Steve : « Ça veut dire qu'on n'a plus besoin de se cacher. »","Onze ans de cachette prennent fin en une phrase d'enfant."),
("Acte V","L'éclair de Thor fait tomber la moitié du masque de Doom : dessous, le visage de Tony Stark.","Thor : « Stark ? » / Steve : « Tony… » / Doom : « Son armure y était encore. Elle attendait quelqu'un à protéger. » / « Je l'ai posée sur mes brûlures. Elle ne connaissait qu'un visage. » / Steve : « Enlève-le. » / Doom : « Elle ne lâche pas. Je voulais sa force. Pas sa fin. »","La grande révélation du film. Doom n'est pas Tony : il a trouvé les nanites de l'armure de Tony dans les ruines où il est mort, et les a posées sur ses brûlures, comme le Doom des comics enfile son masque encore brûlant. Programmées pour protéger Tony, elles ont reconstruit le seul visage qu'elles connaissaient, et elles ne se détachent plus. Le flash-back de l'université montre son vrai visage, celui d'un autre acteur. Double sens pour Steve (« Chez moi, celui qui choisit se met en dernier ») et pour Strange (« J'ai déjà donné une pierre d'infinité pour sauver une seule vie »)."),
("Acte V","Thor refuse de reprendre Mjolnir à Steve, tente de soulever le marteau noir, puis son bras de bois refleurit.","« Il ne veut pas de moi ! Tu entends, Victor ? » / « Robert. Ils le connaîtront. » / « Attends-moi, Robert. C'est toi qui paies. »","Doom avait annoncé que « ce bras » refuserait Thor, et le bras meurt après la grande frappe. Le marteau des indignes ne veut pas de lui : il est donc digne. Une feuille pousse sur le bois mort. Le retournement se fait en riant, sans reprendre Mjolnir, qui reste à Steve pour se battre."),
("Acte V","Bob tombe du ciel.","« Ça va. Je connais. C'est calme, ici. »","Le plus dangereux de tous tombe sans avoir peur. Tout le monde le croit mort ; juste avant la fin, on le revoit au fond d'un cratère, qui respire encore, une ombre refermée sur lui."),
("Radeau","Les deux places vides. Sam sort la liste ; chacun dit un nom.","Scott : « Cassie Lang. » / Ben : « J'ai jamais su leurs noms. Eux, ils savaient le mien. » / Charles : « Et des milliards d'autres. Je les ai tous entendus. On a le temps. Je vais commencer. »","Ça referme Odin, Cassie et Thor en même temps. Les survivants deviennent ceux qui se souviennent."),
("Acte V","Doom vient de prendre le pouvoir des Beyonders.","« Chez moi, celui qui choisit se met en dernier. Toi, tu t'es mis en premier. » « Tu es le seul ici que je n'ai jamais vu venir, Rogers. »","Steve gagne la discussion en perdant tout. Puis il lui tourne le dos."),
("Fin","La danse dans la cuisine.","« Danse avec moi, Steve Rogers. Comme le premier soir. » « Le premier soir, j'avais quatre ans de retard. » « Tu es toujours en retard. Mais tu arrives toujours. » Puis : 1943 — DÉBUT / 2028 — FIN.","La dernière image avant le générique : un homme qui danse mal, et une vie entière en deux dates."),
("Post-générique","Le Radeau tombe sur Battleworld, loin de Doom, dans une cité de tombeaux.","Strange cache la lumière d'un geste ; Doom ne lève pas la tête. Mjolnir est planté à côté de son rocher. Wanda tourne la tête vers l'horizon. T'Challa : « Ici, il ne regarde jamais. Il ne croit pas aux morts. » / « Et les coutures se voient. »","Doom ne découvre jamais le Radeau. Le film s'arrête sur les menaces et les promesses de la suite, sans les expliquer."),
]
momrows=''.join(f'<tr><td>{a}</td><td>{b}</td><td><i>{c}</i></td><td>{d}</td></tr>' for a,b,c,d in moments)
cuts=[
("Série 1","7 coupes","Peggy et Sue font les valises ; le début de Brooklyn ; Ramonda à Talokan ; trois échanges de coups dans la bataille ; trois attaques sur le toit ; les réactions pendant la liste ; deux répliques au Conseil.","≈ 4:30"),
("Série 2","15 coupes","Le Manoir X resserré ; les questions trop explicatives à Loki ; la scène New York / Terre-828 (doublon avec l'acte III) ; Walker contre Sam au Conseil (redit dans la cuisine) ; Talokan et la petite fille ; Atlanta ; Johnny / Joaquin et Ghost dans la cuisine ; plusieurs répliques et coups en trop.","5:55"),
("Série 3","Répliques secondaires","Pour garder la durée après la scène d'Owen : Deadpool (« Tu sais ce qui est drôle ? »), « Si vous nous mentez… », Ben / Scott, Joaquin « Présent », James et le type rouge, Shang-Chi qui dévie, Sam / Joaquin radio, Red Guardian « excellent dans le vide », la vague de Namor.","≈ 2:00"),
("Post-générique","Teasing resserré","La scène de T'Challa ramenée à l'essentiel : le vaisseau, le masque, deux répliques avec Shuri, la cité des morts où Doom ne regarde jamais, « Les coutures se voient ».","≈ 0:50"),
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
("Ben Grimm","Terre-828","Yancy Street, la casquette, porte la branche de Thor à l'arrivée.","Survit."),
("Victor von Doom","Terre-828","L'ami de Reed défiguré par l'accident. Sous le masque, il porte le visage de Tony Stark : les nanites de l'armure de Tony, trouvées dans les ruines où il est mort, ont reconstruit sur ses brûlures le seul visage qu'elles connaissaient ; son vrai visage n'apparaît qu'une fois, à vingt ans. Sa mère a été tuée comme sorcière par son village quand il avait sept ans ; il porte son fichu brûlé au poignet. A laissé mourir la Latvérie pour avoir une chance. Ne cause pas les incursions : il attend la fin pour prendre le pouvoir des Beyonders. Offre une place à Reed, Sue et Franklin, et laisse la vie à Reed pour payer sa dette. Son but : « un monde où ils n'auraient pas pu ».","Gagne. Seul maître de Battleworld, épuisé."),
("Owen Reece","Univers effacé","Le « point immobile ». Ce qu'il touche reste comme c'est : « je sais pas lâcher ». A lâché la main de Marsha une seule fois, à sa demande, et elle est devenue grise. Doom lui promet de la lui rendre. « Je lâcherai pas la sienne. »","Vivant sur Battleworld, endormi, la main serrée sur une main absente. La faille de Doom."),
("Sam Wilson","Terre-616","Captain America. Commande, fait la liste des douze, se met en dernier.","Survit."),
("Bucky Barnes","Terre-616","Ancien député. Parrain de James. Reste.","Meurt dans la cuisine."),
("Thor","Terre-616","Rejoint Loki aux racines, y perd l'œil de Rocket et son bras droit. Stormbreaker devient son bras (le manche est le bras de Groot). Confie Mjolnir à Steve. Le marteau de l'indigne le refuse, son bras refleurit.","Meurt en tuant trois Beyonders."),
("Loki","Hors du temps","Tient l'arbre du temps. A caché les Rogers. Explique comment le fil se donne.","Vivant sur son trône. Sent mourir la branche de Thor."),
("Bob / Sentry","Terre-616","Reçoit la place de Sue, la rend pour suivre Thor.","Tombe du ciel, brisé ; tout le monde le croit mort. Il survit à l'incursion hors du Radeau, protégé par son ombre (il revient dans Secret Wars)."),
("Shuri","Terre-616","Construit la coque. Voit mourir deux Terres. Repère l'autre radeau.","Survit. Retrouve un T'Challa."),
("T'Challa (variant)","L'univers du point bleu repéré par Shuri à l'acte III","Dans son monde, c'est Shuri qui est morte la première. Son vaisseau en vibranium a quitté sa Terre avant la fin et a dérivé jusqu'à Battleworld. Il pose son vaisseau dans la cité des morts, là où Doom ne regarde jamais. Le stratège et le roi des morts de la suite.","Vivant sur Battleworld."),
("Namor","Terre-616","Donne le vibranium, propose d'effacer la mémoire de Steve.","Meurt."),
("America Chavez","Terre-616","Formée à Kamar-Taj. Ouvre la porte du Radeau.","Survit."),
("Shang-Chi","Terre-616","Démasque Strange sur le toit.","Meurt."),
("Scott Lang","Terre-616","Régulateurs de la coque. Cassie lui refuse sa place.","Survit."),
("Cassie Lang","Terre-616","19 ans. « Je veux que quelqu'un, là-bas, sache comment je m'appelle. » Part avec ses amis à la fin de la scène de la balançoire.","Disparaît dans le blanc avec les Young Avengers. On ne sait pas s'ils ont survécu."),
("Les Young Avengers : Kamala Khan, Kate Bishop, Billy et Tommy","Terre-616","L'équipe de Kamala (The Marvels). Billy, Wiccan, et Tommy, retrouvé dans VisionQuest, sont les fils de Wanda dans d'autres corps. Billy : « Quand tout ferme, je sais ouvrir. Je ne la laisserai pas. » Pendant l'incursion, il tire sur le fil qui le relie à sa mère.","Disparaissent dans le blanc. On ne sait pas s'ils ont survécu."),
("Joaquin Torres","Terre-616","Le Faucon. Détourne le regard de Doom.","Meurt."),
("Yelena, Walker, Red Guardian, Ghost","Terre-616","Les Thunderbolts / New Avengers. Le « sale boulot ».","Meurent."),
("Charles Xavier","Terre des X-Men","Échecs avec Erik. Dans le néant, il quitte la protection des régulateurs pour tenir America : la fuite quantique lui retire quarante ans (comme Scott dans la camionnette d'Endgame). Toujours paralysé.","Survit, avec quarante ans de moins."),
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
("Bruce Banner","Terre-616","Bracelet inhibiteur. Dessine les gants de Doom pour qu'il reste un monde pour son fils. Confident d'Owen au château. Refuse de frapper Thor, refuse d'arrêter Thor et Bob.","Sur Battleworld."),
("Wanda Maximoff","—","Prisonnière, source d'énergie des sorcières depuis l'acte II.","Se réveille sur Battleworld."),
("Odin, Frigga","Asgard","Vision aux racines, souvenir d'enfance.","—"),
]
charrows=''.join(f'<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td><td>{d}</td></tr>' for a,b,c,d in chars)

twelve=[("1","America Chavez","Survit"),("2","Reed Richards","Survit"),("3","Shuri","Survit"),("4","Forge","Survit"),("5","Ben Grimm","Survit"),("6","Sam Wilson","Survit"),("7","Thor","Laisse sa place, meurt"),("8","Cyclope","Survit"),("9","Charles Xavier","Survit"),("10","Scott Lang","Survit"),("11","Johnny Storm","Survit"),("12","Bob (place de Sue)","Laisse sa place, tombe du ciel, survit hors du Radeau")]
twrows=''.join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for a,b,c in twelve)

cont=[
("Dates","Le film couvre de 1943 (carton validé) à 2028. Steve rejoint Peggy en 1949. Loki installe les Rogers sur la Terre-828 il y a onze ans."),
("Âges","James : 11 ans. Franklin : 4 ans (son âge à la fin de First Steps). Cassie : 19 ans. L'accident de Reed et Victor : vingt ans avant le film."),
("Règle des semaines","L'autre Terre grandit dans le ciel pendant des semaines. Après le contact, il reste quelques heures (3 h 11 dans l'incursion vue du Wakanda)."),
("Règle du monde quantique","5 heures pour Scott, 5 ans dehors."),
("Le fil de Loki","Il rend invisible aux instruments et aux runes. Il ne se coupe pas : il se donne, une fois, à une seule chose. Il cache ce qui part, pas la porte. Après le don, tout le monde voit les Rogers."),
("Ce qui empêche Doom de voir le Radeau","1. Toutes les lumières de la tour. 2. Forge et Shuri éteignent les runes des sorcières. 3. Thor et Bob attirent son regard vers le ciel. 4. Le fil de Steve efface la trace du Radeau. 5. Strange voit la porte et ment. 6. Sur Battleworld, le Radeau tombe loin de Doom, Strange cache la lumière et il se pose dans la cité des morts. Doom ne découvre jamais le Radeau."),
("Thor","Monte la garde près de Loki entre ses apparitions (d'où sa chaise vide au Conseil). Garde un œil (il sacrifie l'œil de Rocket), perd le bras droit. Pas aveugle. Grâce à la Force d'Odin, le manche de Stormbreaker, taillé dans le bras de Groot, prend racine dans son épaule et devient un bras de bois qui tient la hache pour toujours. Il confie Mjolnir à Steve dans la cuisine (acte III). Mjolnir prouve qu'on est digne, pas qui on est. Il ne remplace jamais Loki."),
("Banner","Bras guéri depuis She-Hulk. Après Spider-Man: Brand New Day, bracelet inhibiteur, bunker vide, lunettes sur la table. Humain au château, géant en armure sur le toit."),
("Wanda","Endormie et enchaînée au château dès l'acte II. Sa magie alimente les sorcières (« quelqu'un qui dort »). Se réveille après le générique."),
("Le Radeau","Jamais « l'Arche ». Douze places, héros seulement. Liste de Sam. Deux places laissées vides. Dix survivants."),
("Civils","Évacués dans des camps à New York, au Wakanda et à Talokan."),
("Stormbreaker","Devient le bras de Thor aux racines (acte II). Meurt avec lui dans le ciel."),
("Mjolnir","Confié à Steve par Thor (acte III). Steve ne s'en sert pas contre des gens : il reste dans la cuisine pendant l'évacuation. Steve le lance sur Doom, qui ne peut pas le soulever, puis le pose debout sur le toit avant de rentrer."),
("La branche de Thor","Cassée de son bras mort et laissée sur son siège : « Il faudra un arbre, là-bas, pour que mon frère puisse venir un jour. » Ben la porte à l'arrivée ; un bourgeon s'ouvre, sans qu'il le voie. Accroche pour le retour de Loki dans Secret Wars."),
("Charles rajeuni","Les régulateurs de Pym sont installés sous chaque siège (montage des semaines). Hors de son siège, Charles est exposé à la fuite quantique, comme Scott dans Endgame : il en ressort avec quarante ans de moins. Cassie évoque la camionnette à l'acte III (« le rat qui a appuyé sur le bouton »)."),
("Chronologie des actes IV et V","Johnny part environ un mois avant son retour. La Terre des X-Men est détruite par Magneto ; trois jours plus tard, Johnny revient et les Beyonders arrivent. Après le contact à New York, il reste trois heures."),
("Doom, Steve et Owen","Doom tutoie Steve et vouvoie Owen. Il sait que Reed lui ment sur les trois passagers cachés, mais ne trouve jamais le Radeau, même sur Battleworld."),
("Fin","Doom gagne. Personne ne survit sur Terre. Dernière image avant le générique : la danse dans la cuisine. Carton « 1943 — DÉBUT / 2028 — FIN ». Après le générique : Battleworld, Doom qui ne voit rien, Wanda, puis le Radeau et le vaisseau de T'Challa dans la cité des morts."),
]
controws=''.join(f'<tr><td><b>{a}</b></td><td>{b}</td></tr>' for a,b in cont)

changes=[
"Le vaisseau s'appelle « le Radeau », jamais « l'Arche ».",
"La liste des douze : America, Reed, Shuri, Forge, Ben, Sam, Thor, Cyclope, Charles, Scott, Johnny, Bob (place de Sue). Steve et Bucky refusent.",
"Le temps : des semaines pendant lesquelles l'autre Terre grandit, puis quelques heures après le contact.",
"Doom n'est pas responsable des incursions. Il attend la fin et prend le pouvoir des Beyonders grâce à Owen Reece. Il gagne.",
"L'équipe de Doom, révélée peu à peu : les trois sorcières, Strange masqué, Clea, Banner, Wanda prisonnière.",
"Thor : un œil et un bras sacrifiés aux racines ; le marteau de l'indigne ; son sacrifice avec Bob contre trois Beyonders (adaptation de Time Runs Out de Hickman).",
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
"Doom approfondi : la Terre-828 qu'il regarde mourir et le fichu de sa mère ; son offre à Reed et sa dette (« Nous sommes quittes ») ; la question des trois passagers ; son but, confié à Owen.",
"Owen approfondi : une scène au château avec Banner (le sablier, Marsha, « Il tient ses promesses ? »).",
"T'Challa : vient de l'univers du point bleu ; scène post-générique courte, en teasing.",
"Charles rajeunit de quarante ans dans le néant (fuite quantique des régulateurs), pour une version plus jeune du personnage dans la suite.",
"Répliques de Steve et de Doom resserrées : moins d'explications, plus de répliques propres à chacun (le projet Insight, la ruelle de Brooklyn, le café apporté aux savants ; « On t'entend arriver depuis trois univers », « Qu'un de nous deux regarde la fin en face »).",
"Une trentaine d'incohérences corrigées (Otto qui « lâche », le Blackbird, Thor et la garde, la chronologie, les heures avant la fin, le tutoiement de Doom, le hangar et l'escalier, etc.).",
"Steve et Doom, deuxième passe : seize répliques réécrites pour retirer les formules toutes faites (« Quelqu'un doit l'être », « Ils fuient. Évidemment. », « Tu crois savoir ») et donner à chacun sa façon de parler. Steve est concret et sec ; Doom est précis, froid, et blessé.",
"Dernière relecture : l'autre Terre est déjà visible, comme une deuxième lune, quand Reed vient chez Steve (James en parle dans le jardin) ; Wong compte les anneaux puis repart chercher Strange ; on explique comment Le Fauve et Forge arrivent à la Watchtower ; Magneto a enfin un moment face à Doom sur le toit ; Bucky suit Steve jusqu'à la cuisine au lieu d'y être déjà.",
"Magneto, avant de détruire sa Terre : la grille d'Auschwitz et le Kaddish, dit seul (« il faut être dix »), jusqu'à « Celui qui fait la paix dans les hauteurs ».",
"Thor : aux racines, le manche de Stormbreaker (le bras que Groot a donné) prend racine dans son épaule et devient son bras. Il confie Mjolnir à Steve. Sur le toit, Steve cloue Doom à genoux avec Mjolnir. Le bras de Thor meurt après la grande frappe, puis refleurit quand le marteau noir le refuse. Une feuille tombe du ciel après sa mort. Il laisse une branche sur son siège.",
"Bob survit à l'incursion, comme Hypérion dans les comics, sans être dans le Radeau : le combat avec Thor est gardé tel quel, mais Bob n'est plus effacé. Il tombe dans la ville, brisé ; juste avant le blanc, on le voit respirer au fond d'un cratère, son ombre refermée sur lui. Il revient, très mal en point, dans Secret Wars.",
"Révélation du visage de Doom : sur le toit, l'éclair de Thor fait tomber la moitié du masque, et Steve, Thor, Sam et Strange voient le visage de Tony Stark. Doom n'est pas Tony : il a posé sur ses brûlures les nanites de l'armure de Tony, trouvées dans les ruines où Tony a claqué des doigts ; programmées pour le protéger, elles ont reconstruit son visage et ne se détachent plus. Le flash-back de l'université montre son « vrai » visage. Tony n'apparaît pas dans le film.",
"Bob et le Néant ne sont plus « enfin d'accord » dans Doomsday : Bob cesse seulement d'avoir peur de son ombre. Leur accord est gardé pour Secret Wars.",
"Pour garder 2 h 50 : descriptions d'action resserrées dans les actes III à V (combat de la rue, citerne, toit, escalier), réplique de Clea et consignes de Peggy raccourcies.",
"Les Young Avengers (Kamala, Kate, Billy, Tommy) viennent chercher Cassie à la fin de la scène de la balançoire, et un plan pendant l'incursion les montre en cercle dans le jardin : Billy sent sa mère et tire sur le fil. Pour garder 2 h 50, des descriptions d'action sont resserrées (combat de la rue, Tribunal Vivant, toit, laboratoire).",
"Les Beyonders effacent les entités, comme dans les comics : deux scènes courtes pendant le voyage de Johnny (les Célestes ; le Tribunal Vivant et Éternité) et un plan de Doom qui regarde mourir Éternité. Le récit de Johnny est raccourci en conséquence.",
"Scène post-générique réécrite : le Radeau tombe loin de Doom, dans une cité de tombeaux wakandaise ; Strange cache la lumière ; Doom ne découvre jamais le Radeau. Mjolnir est planté à côté de son rocher.",
"Pour compenser : les explications de Reed sur la signature de Steve et la redite d'America sur Strange sont raccourcies.",
"Dernière relecture : Thor ne se contredit plus sur Mjolnir (il revient encore quand on l'appelle, mais il hésite) ; Steve ramasse Mjolnir après avoir sauvé Bucky ; la hache est désignée comme son bras ; un bourgeon s'ouvre sur la branche de Thor, sur Battleworld.",
"Quatrième acte coupé en deux pour être plus digeste : l'acte IV va de l'incursion de la Terre des X-Men jusqu'à Magneto et Steve sur le toit ; l'acte V commence au retour de Johnny, trois jours plus tard, et va jusqu'à la danse.",
"Acte V resserré : le toit suit maintenant le compte à rebours de Shuri (vingt minutes, dix, deux), les attaques suivent les ordres de Sam, et la tour soulevée par Owen est coupée. Les redites sur le Radeau et la salle des opérations sont supprimées.",
"Moments forts renforcés : la phrase de Peter sur les grandes responsabilités, la raison de Loki (« Personne ne rend jamais rien »), la prière de Thor resserrée, les répliques d'Odin, la danse finale (Peggy ne parle plus d'une danse « promise » : « Comme le premier soir »).",
"Nouvelle scène courte dans le Radeau : les survivants disent les noms de ceux qui sont restés. Charles termine : « Je vais commencer. »",
"Touche biblique légère, dans l'esprit de Secret Wars : le déluge et le bateau qu'on construit pendant que le monde se noie. Cinq répliques : Reed au Conseil (« Noé avait une promesse : la terre reviendrait. Nous, on construit le bateau sans. »), Diablo qui évacue « deux par deux », Diablo devant l'arc-en-ciel de Thor (la promesse d'après le déluge, tenue à bout de bras), Steve et ceux « qui frappaient contre la coque », Doom et les sept jours de Dieu. Le vaisseau garde son nom : le Radeau.",
"Relecture : la main de Sue sur la chaise vide au Conseil (« à la hauteur d'un enfant de quatre ans ») remplace une phrase ambiguë.",
"Dernière relecture : Cyclope ne prétend plus qu'ils ignoraient qui vivait sur la Terre de Parker ; Steve ne révèle plus la liste de Sam à Doom ; Diablo ne connaît pas le nom de Doom ; Steve ne dit plus que « personne » ne l'a trouvé (Reed l'a trouvé) ; Sam et Thor ne sont plus comptés dans l'escalier ; Cyclope porte Charles jusqu'au Radeau ; Johnny reste attaché à son siège.",
"Corrections de continuité : « douze personnes » ; Doom ne pouvait pas savoir que Steve avait refusé une place ; Sam n'est plus sur le toit à la fin ; la mémoire de Peter rejouée par Charles est identique au prologue.",
]
chrows=''.join(f'<li>{c}</li>' for c in changes)

qs=[
("Durée","Environ 2 h 50, titre et générique compris (2 h 48 avant l'ajout des scènes des entités)."),
("1943","Gardé sur le carton de fin."),
("T'Challa","Univers choisi : celui du point bleu. Scène courte, en teasing."),
("Wanda","Son retour après Multiverse of Madness passe par VisionQuest. Le film ne l'explique pas à l'écran : c'est voulu."),
("Pour la suite","Accroches laissées ouvertes : Mjolnir, laissé debout sur le toit d'un monde effacé ; la branche de Thor, qui bourgeonne sur Battleworld et par laquelle Loki pourrait revenir ; Bob, vivant au fond de son cratère ; Marsha, la promesse que Doom n'a pas tenue ; Wanda réveillée ; Strange, qui a menti ; T'Challa, qui a vu la faille de Doom."),
]
qrows=''.join(f'<tr><td><b>{a}</b></td><td>{b}</td></tr>' for a,b in qs)

css="""@page{size:A4;margin:16mm 15mm}body{font-family:Georgia,serif;font-size:10pt;color:#1a1a1a;line-height:1.4}
h1{font-size:22pt;margin:0 0 4px}h2{font-size:14pt;border-bottom:2px solid #222;padding-bottom:3px;margin-top:22px;page-break-after:avoid}
.sub{color:#555;margin-bottom:14px}table{border-collapse:collapse;width:100%;margin:6px 0 10px;page-break-inside:auto}
td,th{border:1px solid #bbb;padding:4px 6px;vertical-align:top;text-align:left;font-size:9pt}th{background:#eee}
tr{page-break-inside:avoid}tr.act td{background:#222;color:#fff;font-weight:bold}.note{background:#f4f1e8;border-left:4px solid #b08d3c;padding:8px 10px;margin:8px 0}
li{margin-bottom:4px}.pb{page-break-before:always}"""
html_=f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><style>{css}</style></head><body>
<h1>Avengers : Doomsday — ma version</h1><div class="sub">Étape 9 : livrables — dossier final</div>
<div class="note"><b>Version finale.</b> Le scénario final est joint à part. Durée mesurée : environ 2 h 50, titre et générique compris. Ce dossier commence par les moments qui doivent rester en tête après le film : ce qu'on voit, la réplique, et pourquoi ça marque. Le plus souvent, c'est parce que le moment a été préparé plus tôt.</div>
<h2>1. Les moments qui marquent</h2>
<table><tr><th>Où</th><th>Le moment</th><th>La réplique ou l'image</th><th>Pourquoi ça marque</th></tr>{momrows}</table>
<h2 class="pb">2. Coupes appliquées</h2>
<p>Toutes validées et appliquées. Aucune n'enlève un personnage ni une information nécessaire à l'intrigue.</p>
<table><tr><th>Série</th><th>Quoi</th><th>Détail</th><th>Gain</th></tr>{cutrows}</table>
<p>Ajouts depuis l'étape 8 : la scène de Doc Ock dans le prologue, Franklin à 4 ans, la profondeur de Doom, la scène d'Owen et Banner, l'arrivée de T'Challa.</p>
<h2>3. Minutage</h2>
<p>Mesuré en format standard (1 page ≈ 1 minute). À la durée des scènes s'ajoutent le titre (1 min) et le générique (8 min).</p>
<table><tr><th>Partie</th><th>Durée</th></tr>{sumrows}<tr><td>Titre + générique</td><td>9:00</td></tr><tr><th>Total</th><th>{mmss(film+9)}</th></tr></table>
<h3>Scène par scène</h3>
<table><tr><th>#</th><th>Scène</th><th>Début</th><th>Durée</th></tr>{''.join(rows)}</table>
<h2 class="pb">4. Personnages</h2>
<table><tr><th>Personnage</th><th>Univers</th><th>Rôle</th><th>À la fin</th></tr>{charrows}</table>
<h2>5. Les douze places du Radeau</h2>
<p>Liste écrite par Sam, lue dans le hangar, son nom en dernier. Sue a donné sa place à Bob. Steve et Bucky ont refusé.</p>
<table><tr><th>#</th><th>Place</th><th>Sort</th></tr>{twrows}</table>
<p><b>Dix survivants :</b> America, Reed, Shuri, Forge, Ben, Sam, Cyclope, Charles, Scott, Johnny. Deux sièges restent vides, la branche de Thor attachée sur le sien.</p>
<h2>6. Fiche de continuité</h2>
<table>{controws}</table>
<h2>7. Liste des changements</h2>
<p>Par rapport à ton texte de départ, validés étape par étape :</p><ul>{chrows}</ul>
<h2>8. Décisions prises et accroches pour la suite</h2>
<table>{qrows}</table>
</body></html>"""
open('dossier9.html','w').write(html_)
print('film', mmss(film), 'total', mmss(film+9))
