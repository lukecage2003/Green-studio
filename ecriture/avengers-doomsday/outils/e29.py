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
E=[("Quand la fumée se dissipe, Doom est toujours debout. Un genou plié. Une fissure dans le masque. C'est tout.\nIl se redresse.\n",
"""Quand la fumée se dissipe, Doom est toujours debout. Un genou plié. La moitié du masque s'est détachée. Elle tombe sur le béton et tinte.
Sous le métal, il n'y a pas de brûlure. Il y a un visage. Plus vieux. Plus dur. Une barbe taillée au cordeau. Un visage que la moitié des gens sur ce toit ont vu mourir.
Thor le fixe de son seul œil.
@Thor: Stark ?
@Steve: (un souffle) Tony…
Sam recule d'un pas. Strange ferme les yeux.
@Doom: Non.
Il ramasse la moitié du masque. Il la regarde, elle, pas eux.
@Doom: Mon visage, je l'ai laissé dans un laboratoire, à vingt ans. Celui-là, je l'ai pris chez vous. Le seul homme du multivers qui ait claqué des doigts contre la fin de tout.
@Steve: Il en est mort.
@Doom: Je voulais son visage. Pas sa fin.
Il remet le métal en place. Il se referme mal. Une fissure reste, du front au menton.
Il se redresse.
"""),
("Pour la seule fois du film, on voit son visage en entier : beau, sérieux,","Pour la seule fois du film, on voit son vrai visage en entier : beau, sérieux,"),
]
for a,b in E: rep(a,b)
for f in files: open(f,'w').write(txt[f])
print('ok')
