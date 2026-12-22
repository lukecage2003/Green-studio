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
E=[("Et derrière lui, son ombre s'étend : le Néant, immense, qui pour une fois ne lui fait plus peur. Les deux ensemble. Enfin d'accord.",
"Et derrière lui, son ombre s'étend : le Néant, immense, qui pour une fois ne lui fait plus peur."),
("Une feuille sort de l'écorce grise. Verte. Puis une autre. Le bois reprend sa couleur, de l'épaule jusqu'aux doigts. Les doigts se referment.",
"Une feuille sort de l'écorce grise. Verte. Le bois reprend sa couleur jusqu'aux doigts, qui se referment."),
("Bucky retient une voiture qui allait rouler sur une poussette. Gambit charge une carte, hésite, la range.","Bucky retient une voiture qui allait rouler sur une poussette."),
("Magneto sent ce qu'il vient de faire. Il ouvre la main. Ils retombent ensemble sur une pile de sacs-poubelle.","Magneto ouvre la main. Ils retombent sur une pile de sacs-poubelle."),
]
for a,b in E: rep(a,b)
for f in files: open(f,'w').write(txt[f])
print('ok')
