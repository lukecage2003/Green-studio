p='/tmp/claude-0/s/561562004641/scratchpad/ed/dossier.py'; s=open(p).read()
s=s.replace('("Durée","Environ 2 h 48, titre et générique compris (2 h 48 validé, plus une minute pour les répliques sur Noé)."),','("Durée","Environ 2 h 48, titre et générique compris. Validé."),')
moments='''moments=[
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
("Acte IV","La citerne au-dessus de la foule.","Pendant dix secondes, les deux équipes sauvent les mêmes gens. « On reprend ? » « On reprend. » Mais plus lentement.","La guerre entre héros s'arrête sans un discours."),
("Acte IV","L'arc-en-ciel de Thor entre les deux Terres.","Diablo : « Après le déluge, il y a eu un arc dans le ciel. Une promesse : plus jamais. Cette fois, c'est un homme qui la tient à bout de bras. »","Une image biblique sur un plan spectaculaire, sans jamais insister."),
("Acte IV","Magneto détruit sa Terre, puis Steve le retrouve sur un toit.","« Pas une de plus. » / « Vous allez me dire que j'ai fait le bon choix. » « Non. Je vais juste rester là. »","Le moment le plus dur du film, suivi du plus simple."),
("Acte IV","Johnny revient des Beyonders, les cheveux blancs.","« Ce n'était pas un message, Reed. C'était un inventaire. Ils ne nous détestent pas. Ils rangent. »","La menace est encore plus effrayante parce qu'elle est indifférente."),
("Acte IV","Sam lit sa liste ; Sue reste avec Franklin.","« Et le dernier nom, c'est le mien. » / « Je sais quel âge il a. Je l'ai porté. »","Les choix du film ont un prix, et on le voit sur des visages."),
("Acte IV","Steve donne le fil au Radeau.","James : « Papa. J'ai froid. » Steve : « Ça veut dire qu'on n'a plus besoin de se cacher. »","Onze ans de cachette prennent fin en une phrase d'enfant."),
("Acte IV","Thor tente de soulever le marteau noir, puis Mjolnir revient à lui.","« Il ne veut pas de moi ! Tu entends, Victor ? » / « Robert. Ils le connaîtront. » / « Attends-moi, Robert. C'est toi qui paies. »","Doom avait préparé Thor à se croire indigne. Le retournement se fait en riant."),
("Acte IV","Bob s'efface dans le ciel.","« Ça va. Je connais. C'est calme, ici. »","Le plus dangereux de tous meurt sans avoir peur."),
("Radeau","Les deux places vides. Sam sort la liste ; chacun dit un nom.","Scott : « Cassie Lang. » / Ben : « J'ai jamais su leurs noms. C'est ça le pire. » / Charles : « Et des milliards d'autres. Je les ai tous entendus. On a le temps. Je vais commencer. »","Ça referme Odin, Cassie et Thor en même temps. Les survivants deviennent ceux qui se souviennent."),
("Acte IV","Doom vient de prendre le pouvoir des Beyonders.","« Chez moi, celui qui choisit se met en dernier. Toi, tu t'es mis en premier. » « Tu es le seul ici que je n'ai jamais vu venir, Rogers. »","Steve gagne la discussion en perdant tout. Puis il lui tourne le dos."),
("Fin","La danse dans la cuisine.","« Danse avec moi, Steve Rogers. Comme le premier soir. » « Le premier soir, j'avais quatre ans de retard. » « Tu es toujours en retard. Mais tu arrives toujours. » Puis : 1943 — DÉBUT / 2028 — FIN.","La dernière image avant le générique : un homme qui danse mal, et une vie entière en deux dates."),
("Post-générique","Le Radeau tombe sur Battleworld.","Doom, pour la première fois, ne dit rien. Wanda tourne la tête. T'Challa : « Les coutures se voient. »","Le film s'arrête sur trois menaces pour la suite, sans les expliquer."),
]
momrows=''.join(f'<tr><td>{a}</td><td>{b}</td><td><i>{c}</i></td><td>{d}</td></tr>' for a,b,c,d in moments)
'''
a='cuts=['
assert s.count(a)==1; s=s.replace(a,moments+a,1)
# change list
a2='"Touche biblique légère'
add=('"Moments forts renforcés : la phrase de Peter sur les grandes responsabilités, la raison de Loki (« Personne ne rend jamais rien »), la prière de Thor resserrée, les répliques d\'Odin, la danse finale (Peggy ne parle plus d\'une danse « promise » : « Comme le premier soir »).",\n'
     '"Nouvelle scène courte dans le Radeau : les survivants disent les noms de ceux qui sont restés. Charles termine : « Je vais commencer. »",\n')
assert s.count(a2)==1; s=s.replace(a2,add+a2,1)
# sections
old_note_start='<div class="note"><b>Version finale.</b>'
i=s.index(old_note_start); j=s.index('</div>',i)+6
s=s[:i]+'<div class="note"><b>Version finale.</b> Le scénario final est joint à part. Durée mesurée : environ {mmss(film+9)}, titre et générique compris. Ce dossier commence par les moments qui doivent rester en tête après le film : ce qu\'on voit, la réplique, et pourquoi ça marque. Le plus souvent, c\'est parce que le moment a été préparé plus tôt.</div>\n<h2>1. Les moments qui marquent</h2>\n<table><tr><th>Où</th><th>Le moment</th><th>La réplique ou l\'image</th><th>Pourquoi ça marque</th></tr>{momrows}</table>'+s[j:]
for k,(o,n) in enumerate([("<h2>1. Coupes appliquées","<h2 class=\"pb\">2. Coupes appliquées"),("<h2>2. Minutage","<h2>3. Minutage"),("3. Personnages","4. Personnages"),("<h2>4. Les douze places","<h2>5. Les douze places"),("<h2>5. Fiche de continuité","<h2>6. Fiche de continuité"),("<h2>6. Liste des changements","<h2>7. Liste des changements"),("<h2>7. Décisions prises","<h2>8. Décisions prises")]):
    assert s.count(o)==1,o; s=s.replace(o,n)
open(p,'w').write(s)
print('patched')
