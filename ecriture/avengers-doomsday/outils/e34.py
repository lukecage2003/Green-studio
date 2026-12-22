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
E=[("""@Doom: Non.
Il ramasse la moitié du masque. Il la regarde, elle, pas eux.
@Doom: Mon visage, je l'ai laissé dans un laboratoire, à vingt ans. Celui-là, je l'ai pris chez vous. Le seul homme du multivers qui ait claqué des doigts contre la fin de tout.
@Steve: Il en est mort.
@Doom: Je voulais son visage. Pas sa fin.
""","""@Doom: Non.
Il ramasse la moitié du masque. Il la regarde, elle, pas eux.
@Doom: Chaque monde a un homme qui le tient debout. Quand il tombe, son monde commence à mourir. Le vôtre a commencé le jour où il a claqué des doigts.
@Doom: Ceux qui comptent les mondes ne regardent pas les visages. Ils cherchent ce qui tient. (un temps) Alors j'ai pris ce qui tenait.
@Steve: Tu as pris un mort.
@Doom: Loki t'a caché sous un fil, Rogers. Moi, sous un visage. Eux ne voient pas la différence.
@Doom: Le mien, je l'ai laissé dans un laboratoire, à vingt ans. Je voulais le sien. Pas sa fin.
"""),
("Quelque chose dans leur géométrie change. Ils regardent. Peut-être.","Quelque chose dans leur géométrie change. Ils le regardent, lui. Comme on vérifie un nom sur une liste."),
]
for a,b in E: rep(a,b)
for f in files: open(f,'w').write(txt[f])
print('ok')
