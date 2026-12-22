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
("@Tommy: Une équipe.\n@Kate: Sans nom.\n",""),
("Scott regarde ce gamin. Il ne sait pas s'il doit le croire. Cassie embrasse son père sur le front et monte dans la voiture.","Cassie embrasse son père sur le front et monte dans la voiture."),
("@Kate: Qui ?\n@Billy: Maman. (il ouvre les yeux ; ils sont bleus) Elle est avec lui.","@Billy: Maman. (il ouvre les yeux ; ils sont bleus) Elle est avec lui."),
("Reed ne répond pas. Il range l'information quelque part. On le voit faire.\n",""),
("— Joaquin tourne autour du toit, très vite, des boucles serrées, toujours entre Doom et la façade nord. La façade où se trouve l'escalier de service.",
 "— Joaquin tourne autour du toit, très vite, toujours entre Doom et la façade nord, celle de l'escalier de service."),
("Doom lève les yeux vers lui. Il le suit un instant. Puis son regard glisse vers la façade nord. Vers les fenêtres de l'escalier. Derrière l'une d'elles, une silhouette passe. Un bras de pierre orange. Ben.",
 "Doom le suit un instant. Puis son regard glisse vers les fenêtres de l'escalier. Derrière l'une d'elles passe un bras de pierre orange. Ben."),
("Thor lève son œil vers le masque. Il ne voit qu'une armure. Mais il a entendu le pas. Lourd. Un pas qui fait trembler le béton, et qui hésite quand même.",
 "Thor lève son œil vers le masque. Il a reconnu le pas. Lourd, et qui hésite quand même."),
("Thor fait un pas en avant. Il lève son bras de bois. Ce qu'il reste de la Force d'Odin remonte dans l'écorce, faiblement, comme une braise qu'on souffle. Au bout, la lame de Stormbreaker s'allume.",
 "Thor lève son bras de bois. Ce qu'il reste de la Force d'Odin y remonte, comme une braise qu'on souffle. La lame de Stormbreaker s'allume."),
]
for a,b in E: rep(a,b)
for f in files: open(f,'w').write(txt[f])
print('ok')
