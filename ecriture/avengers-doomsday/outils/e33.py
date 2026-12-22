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
E=[("Une armure grise et verte, rivetée, forgée dans le château de pierre. Un masque de métal à l'image de celui de Doom, trop petit pour la tête qu'il cache.",
"Une armure grise et verte, rivetée. Un masque à l'image de celui de Doom, trop petit pour la tête qu'il cache."),
("SHURI, en civil, une tablette sur les genoux. NAMOR, droit comme un roi qui n'a pas été invité. AMERICA CHAVEZ, en veste de Kamar-Taj, les pieds sur une chaise.",
"SHURI, une tablette sur les genoux. NAMOR, droit comme un roi qui n'a pas été invité. AMERICA CHAVEZ, les pieds sur une chaise."),
("Sur un écran, la dernière étoile d'Éternité s'éteint. Dans un coin de la salle, Banner a lâché son crayon. Ses dessins de gants glissent par terre.",
"Sur un écran, la dernière étoile d'Éternité s'éteint. Dans un coin, Banner a lâché son crayon."),
]
for a,b in E: rep(a,b)
for f in files: open(f,'w').write(txt[f])
print('ok')
