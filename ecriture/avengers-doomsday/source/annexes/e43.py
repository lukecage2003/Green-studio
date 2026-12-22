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
("Reed recule d'un pas.\nSur l'écran, ses propres calculs. Des semaines de travail. Une courbe qui converge vers un point. Un seul. Ici. Cette Terre. Cette ville.",
 "Sur l'écran, des semaines de calculs convergent vers un point. Ici. Cette ville."),
("Doom se tourne vers la baie vitrée. Dehors, au-dessus de New York, le ciel commence à blanchir. Pas l'aube : autre chose. Une lumière sans couleur.\n@Doom: Je te connais, Reed. Ce soir encore, tu vas essayer de sauver tout le monde. Et ce soir encore, tu n'en sauveras aucun.\nReed ne répond pas. Pour une fois, il n'essaie pas.\n",
 "Dehors, au-dessus de New York, le ciel commence à blanchir. Pas l'aube : une lumière sans couleur.\n"),
("Dans l'embrasure de la porte, deux silhouettes en manteaux de sorciers, le visage caché par des masques de métal lisses. Un homme. Une femme. Elles ne bougent pas.",
 "Dans l'embrasure de la porte, deux sorciers, un homme et une femme, le visage caché par des masques de métal lisses."),
]
for a,b in E: rep(a,b)
for f in files: open(f,'w').write(txt[f])
print('ok')
