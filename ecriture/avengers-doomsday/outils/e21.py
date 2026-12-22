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
("Une autre Terre arrive. Dans quelques semaines, elle sera dans notre ciel. Pâle, d'abord. Puis de plus en plus grosse.",
 "Une autre Terre arrive. Elle est déjà dans notre ciel. Pâle. Les gens la prennent pour une deuxième lune. Elle va grossir, pendant des semaines."),
("La lune pâle est plus grosse ce soir. Elle éclaire la pelouse.",
 "Dans le ciel, à côté de la Lune, une deuxième lune, pâle. Un peu plus grosse que la semaine dernière."),
("Elle regarde la lune.","Elle regarde la deuxième lune."),
("Wong a commencé à compter.","Wong a commencé à compter. Puis il est reparti."),
("Il cherche Strange. Il y a deux ans,","Il cherche encore Strange. Il y a deux ans,"),
("Reed et LE FAUVE, côte à côte devant la console, comme deux collègues qui se seraient toujours connus.",
 "Reed et LE FAUVE, côte à côte devant la console, comme deux collègues qui se seraient toujours connus. Charles les a envoyés, lui et Forge, par un portail d'America."),
("Il s'écrase contre une antenne.\n",
 "Il s'écrase contre une antenne.\n— Magneto lève la main vers l'armure. Il cherche le métal. Il le trouve. Il serre. L'armure ne plie pas : elle sonne, comme une cloche, et c'est Magneto qui recule, du sang au nez.\n@Doom: Ce métal vient d'un univers qui n'existe plus. Il n'écoute plus personne. (un temps) Tu devrais comprendre, Lehnsherr.\nMagneto baisse la main.\n"),
("Il marche vers l'escalier. Il rentre chez lui.","Il marche vers l'escalier. Il rentre chez lui. Bucky le suit, sans un mot."),
("James est assis sur le comptoir. Bucky à côté de lui, un bras autour de ses épaules. Sue est sur le canapé,",
 "James est assis sur le comptoir. Sue est sur le canapé,"),
("Steve entre. Il saigne encore au front. Il ne dit rien.",
 "Steve entre. Il saigne encore au front. Bucky va s'asseoir à côté de James et lui passe un bras autour des épaules. Personne ne dit rien."),
]
for a,b in E: rep(a,b)
for f in files: open(f,'w').write(txt[f])
print('ok',len(E))
