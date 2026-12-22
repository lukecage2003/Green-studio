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
("Une heure plus tard. Tout le monde est là. Avengers, Thunderbolts, Quatre Fantastiques, X-Men. Charles au premier rang. Magneto au fond, contre le mur. Thor, assis sur une caisse, le bras tremblant. Johnny, enveloppé dans une couverture, entre Sue et Ben.",
 "Une heure plus tard. Tout le monde est là. Charles au premier rang, Magneto au fond, contre le mur. Johnny, enveloppé dans une couverture, entre Sue et Ben."),
("Le Radeau est fini. Une coque noire et argent, lisse, sans hublot, posée au centre du hangar comme une graine. À l'intérieur, on devine onze sièges en cercle, autour d'un cercle tracé au sol : la place d'America. Douze places en tout.",
 "Le Radeau est fini. Une coque noire et argent, sans hublot, posée au centre du hangar comme une graine. Onze sièges en cercle, autour de la place d'America. Douze places."),
("Rien. Une étincelle. Le portail s'ouvre sur un centimètre et se referme en grésillant. Au plafond, des signes pâles apparaissent sur le béton, comme gravés par une main invisible : les runes du toit, qui descendent à travers la tour.",
 "Une étincelle. Le portail s'ouvre sur un centimètre et se referme en grésillant. Au plafond apparaissent les runes du toit, qui descendent à travers la tour."),
("Il lance le bouclier. Cyclope tire. Le bouclier encaisse, dévie, revient vers Sam en traçant une courbe. Cyclope le suit des yeux une demi-seconde de trop.",
 "Il lance le bouclier. Cyclope tire. Le bouclier dévie le rayon et revient vers Sam. Cyclope le suit des yeux une demi-seconde de trop."),
("Je suis resté cinq heures là-dedans. Dehors, il s'était passé cinq ans.","Cinq heures là-dedans, et dehors, cinq ans."),
]
for a,b in E: rep(a,b)
for f in files: open(f,'w').write(txt[f])
print('ok')
