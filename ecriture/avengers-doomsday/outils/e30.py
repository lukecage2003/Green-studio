import os,glob
R='/tmp/claude-0/s/561562004641/scratchpad/remix/'; os.chdir(R)
files=['scenario.html']+sorted(glob.glob('e4/*.txt'))
txt={f:open(f).read() for f in files}
cut=txt['scenario.html'].index('<div class="act">TROISIÈME ACTE</div>')
def body(f): return txt[f][:cut] if f=='scenario.html' else txt[f]
def rep(a,b):
    hits=[f for f in files if body(f).count(a)]
    assert len(hits)==1 and body(hits[0]).count(a)==1,(a[:70],hits)
    f=hits[0]
    if f=='scenario.html':
        s=txt[f]; txt[f]=s[:cut].replace(a,b)+s[cut:]
    else: txt[f]=txt[f].replace(a,b)
E=[
("Il saute, les ailes de ses chevilles battant l'air, le poing levé. Doom ne bouge pas. Aux trois coins du toit, les sorcières encapuchonnées psalmodient, à genoux devant les signes qu'elles ont tracés à la craie. Un cercle de runes s'allume autour de Doom. Namor le traverse et ressort de l'autre côté du toit, comme s'il avait sauté dans une piscine vide. Il s'écrase contre une antenne.",
 "Il saute, le poing levé. Doom ne bouge pas. Aux trois coins du toit, les sorcières psalmodient. Un cercle de runes s'allume. Namor le traverse comme une piscine vide et s'écrase contre une antenne."),
("Cyclope tire, d'instinct, et coupe le câble électrique qui pend sous la citerne avant qu'il fasse une étincelle. Sam s'envole et pousse la citerne vers le haut, loin des gens.",
 "Cyclope tire et coupe le câble sous la citerne avant l'étincelle. Sam pousse la citerne vers le haut, loin des gens."),
("Il croise deux gardes, les salue. Il entre dans la salle des opérations, vide. Sur les écrans, des cartes, des calculs, des cercles rouges sur des villes de l'autre Terre. Le pompier regarde longtemps.",
 "Il entre dans la salle des opérations, vide. Sur les écrans, des cercles rouges sur des villes de l'autre Terre. Le pompier regarde longtemps."),
("Il tend le bras vers Joaquin au lieu de résister. Magneto le tire, Bucky se laisse tirer, et attrape Joaquin au passage par le col. Le bras de métal les porte tous les deux.",
 "Il tend le bras vers Joaquin au lieu de résister. Magneto le tire, et Bucky attrape Joaquin au passage par le col."),
("Un rayon. Sam pivote, le bouclier le prend, le rayon ricoche contre une façade et découpe une enseigne. Un deuxième. Sam plonge entre deux voitures qui flottent. Le rayon les traverse toutes les deux.",
 "Un rayon. Le bouclier le prend, le rayon découpe une enseigne. Un deuxième traverse deux voitures qui flottent."),
("Gambit lance une poignée de cartes, Yelena court sous les explosions. Elle arrive au contact. Un couteau, deux, trois. Ils glissent sur l'armure.",
 "Gambit lance ses cartes, Yelena court sous les explosions. Trois couteaux glissent sur l'armure."),
("comme deux collègues qui se seraient toujours connus. Charles les a envoyés, lui et Forge, par un portail d'America.",
 "comme deux collègues de toujours. Charles les a envoyés, lui et Forge, par un portail d'America."),
("@Clea: Il avait provoqué une incursion. Je l'ai emmené la réparer. Nous sommes arrivés trop tard. Puis à la suivante, trop tard. Toujours trop tard. Victor, lui, était déjà là.",
 "@Clea: Nous arrivions toujours trop tard. Victor, lui, était déjà là."),
("Ceux qui savent cuisiner, avec la dame en jaune. Ceux qui ne savent rien faire, vous allez apprendre à monter une tente.",
 "Ceux qui ne savent rien faire, vous allez apprendre à monter une tente."),
]
for a,b in E: rep(a,b)
for f in files: open(f,'w').write(txt[f])
print('ok')
