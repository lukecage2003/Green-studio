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
("@Thor: Depuis Jane, il n'est jamais vraiment revenu vers moi. Il cherchait quelqu'un. (un temps) Il t'a déjà choisi une fois.",
 "@Thor: Depuis Jane, il revient quand je l'appelle. Mais il hésite, maintenant. Il cherche quelqu'un. (un temps) Il t'a déjà choisi une fois."),
("Thor regarde Stormbreaker. Il fixe le ciel, l'autre Terre, la nôtre.","Thor regarde la lame, au bout de son bras de bois. Il fixe le ciel, l'autre Terre, la nôtre."),
("@Shuri: (radio, tout bas) Il nous faut vingt minutes. Pas une de moins.\nIl lève la main.","@Shuri: (radio, tout bas) Il nous faut vingt minutes. Pas une de moins.\nDoom lève la main."),
("Steve se relève. Il saigne au front. Il marche vers Owen. Pas vers Doom.","Steve se relève. Il saigne au front. Il ramasse Mjolnir. Il marche vers Owen. Pas vers Doom."),
("Tous, sauf Sam et Thor, restés sur le toit.","Tous, sauf Sam et Thor, qui montent sur le toit avec les autres."),
("Puis Ben, qui porte dans ses deux mains de pierre la branche de Thor, comme on porte quelqu'un.",
 "Puis Ben, qui porte dans ses deux mains de pierre la branche de Thor, comme on porte quelqu'un. Au bout de la branche, un bourgeon s'ouvre. Une feuille. Ben ne la voit pas."),
]
for a,b in E: rep(a,b)
for f in files: open(f,'w').write(txt[f])
print('ok',len(E))
