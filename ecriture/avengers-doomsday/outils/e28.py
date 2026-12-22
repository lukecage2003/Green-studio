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
E=[("La couleur quitte Bob en premier. L'or devient gris. Le noir devient gris. Il flotte, immobile, de plus en plus pâle.\n@Bob: (tout bas) Ça va. Je connais. C'est calme, ici.\nIl n'y a plus rien à l'endroit où il était. Seulement une goutte d'ombre, minuscule, qui tombe vers la ville comme de l'encre. Personne ne la voit.\n",
"Une des formes se penche vers Bob. Sa lumière vacille. L'or devient gris, par plaques, comme une peinture qui s'écaille.\n@Bob: (tout bas) Ça va. Je connais. C'est calme, ici.\nIl ne vole plus. Il tombe. Une traînée d'or et de fumée noire, à travers les nuages, vers la ville. Elle disparaît entre les immeubles.\n"),
("Au-dessus de lui, les Beyonders s'arrêtent. Quelque chose dans leur géométrie change.",
"Loin en bas, au fond d'une avenue effondrée, un cratère. Au fond du cratère, une forme grise, fendue comme une statue. Elle respire encore. Autour d'elle, une ombre se referme, comme une main autour d'une bougie.\nAu-dessus de lui, les Beyonders s'arrêtent. Quelque chose dans leur géométrie change."),
]
for a,b in E: rep(a,b)
for f in files: open(f,'w').write(txt[f])
print('ok')
