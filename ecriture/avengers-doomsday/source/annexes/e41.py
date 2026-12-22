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
("— Sam remonte en flèche. Cyclope le suit du regard, la main à la visière. Un rayon. Le bouclier le prend, le rayon découpe une enseigne. Un deuxième traverse deux voitures qui flottent.",
 "— Sam remonte en flèche. Cyclope tire. Le bouclier prend le rayon, qui découpe une enseigne."),
("Il lance le bouclier. Cyclope tire. Le bouclier dévie le rayon et revient vers Sam. Cyclope le suit des yeux une demi-seconde de trop. Sam est déjà sur lui. Ils roulent ensemble du toit du bus jusqu'au bitume.",
 "Il lance le bouclier. Cyclope le suit des yeux une demi-seconde de trop. Sam est déjà sur lui. Ils roulent du toit du bus jusqu'au bitume."),
("Le bras gauche de Bucky se lève tout seul. Le métal veut rejoindre Magneto. Bucky est soulevé du sol, un mètre, deux mètres, traîné par son propre bras.",
 "Le bras gauche de Bucky se lève tout seul. Bucky est soulevé du sol, traîné par son propre bras."),
("Il tend le bras vers Joaquin au lieu de résister. Magneto le tire, et Bucky attrape Joaquin au passage par le col. Magneto ouvre la main. Ils retombent sur une pile de sacs-poubelle.",
 "Au lieu de résister, il se laisse tirer et attrape Joaquin au passage par le col. Magneto ouvre la main. Ils retombent sur des sacs-poubelle."),
("Devant lui, assis sur rien, un géant à trois visages : l'un sévère, l'un doux, le troisième sous un voile. LE TRIBUNAL VIVANT, entouré de balances, un univers dans chaque plateau. Les formes l'entourent déjà.",
 "Devant lui, un géant à trois visages, entouré de balances : LE TRIBUNAL VIVANT. Les formes l'entourent déjà."),
("Plus loin, une silhouette faite de nuit, des galaxies dans la poitrine. ÉTERNITÉ. Elle ne se défend pas. Ses étoiles s'éteignent une par une, comme des fenêtres le soir dans une ville qui va dormir.",
 "Plus loin, ÉTERNITÉ, une silhouette faite de nuit. Ses étoiles s'éteignent une par une, comme des fenêtres le soir."),
("Le bus scolaire tombe. Thor plante son bras de bois dans le bitume. Des racines jaillissent de la chaussée, rattrapent le bus à un mètre du sol et le reposent sur ses roues. La porte s'ouvre. Des enfants en sortent en pleurant.",
 "Le bus scolaire tombe. Thor plante son bras de bois dans le bitume. Des racines rattrapent le bus à un mètre du sol. Des enfants en sortent en pleurant."),
("— Namor attaque le premier. Il saute, le poing levé. Doom ne bouge pas. Aux trois coins du toit, les sorcières psalmodient. Un cercle de runes s'allume. Namor le traverse comme une piscine vide et s'écrase contre une antenne.",
 "— Namor attaque le premier. Aux trois coins du toit, les sorcières psalmodient. Namor traverse un cercle de runes comme une piscine vide et s'écrase contre une antenne."),
("— Magneto lève la main vers l'armure. Il cherche le métal. Il le trouve. Il serre. L'armure ne plie pas : elle sonne, comme une cloche, et c'est Magneto qui recule, du sang au nez.",
 "— Magneto serre le poing vers l'armure. Elle ne plie pas : elle sonne, comme une cloche, et c'est Magneto qui recule, du sang au nez."),
("— Diablo se téléporte, encore et encore, tout autour de Doom. Un coup de pied, disparu. Un coup de poing, disparu. Il gagne trois secondes. Puis Doom le saisit au vol par la queue, sans même regarder.",
 "— Diablo se téléporte tout autour de Doom. Il gagne trois secondes. Puis Doom le saisit au vol par la queue, sans regarder."),
("— Le hangar de la Watchtower. Les marques à la craie disparaissent sous une coque noire et argent. Shuri soude. Scott installe les régulateurs, un sous chaque siège, en vérifiant trois fois.",
 "— Le hangar. Une coque noire et argent recouvre les marques à la craie. Scott installe les régulateurs en vérifiant trois fois."),
("— America dans le hangar, au centre de la coque. Elle ouvre un portail. Il tient trois secondes. Elle tombe à genoux. Shang-Chi l'aide à se relever. Elle recommence.",
 "— America ouvre un portail. Il tient trois secondes. Elle tombe à genoux. Shang-Chi l'aide à se relever. Elle recommence."),
("— La salle d'entraînement. Walker et Yelena se disputent. Bob est assis dans un coin. Une ombre autour de lui grandit, puis se rétracte. Red Guardian lui tend une barre chocolatée.",
 "— Bob, seul dans un coin. Une ombre autour de lui grandit, puis se rétracte. Red Guardian lui tend une barre chocolatée."),
]
for a,b in E: rep(a,b)
for f in files: open(f,'w').write(txt[f])
print('ok')
