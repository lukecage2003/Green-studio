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
("Un camion-citerne s'est soulevé du sol, poussé par la gravité qui hésite. Il tourne lentement sur lui-même au-dessus de la foule qui fuit vers le portail d'America.",
 "Un camion-citerne s'est soulevé du sol. Il tourne lentement au-dessus de la foule qui fuit vers le portail d'America."),
("Dans la rue, un bus scolaire flotte au-dessus du trottoir, l'arrière en l'air. Des enfants à l'intérieur. Steve pose la vieille dame. Il court vers le bus. Il ne peut pas l'atteindre. Il est trop haut.",
 "Dans la rue, un bus scolaire flotte au-dessus du trottoir, des enfants à l'intérieur. Steve pose la vieille dame et court. Le bus est trop haut."),
("GAMBIT est sous le pilier, dans l'eau jusqu'aux genoux. Il plaque les deux mains contre le béton. Le béton se met à rougeoyer, de plus en plus fort, chargé d'énergie.",
 "GAMBIT est sous le pilier, dans l'eau jusqu'aux genoux. Il plaque les mains contre le béton, qui se met à rougeoyer."),
("Au pied du trône, Thor, assis sur une marche, son bras de bois posé sur les genoux. Il est là depuis des semaines. Il ne s'est pas rasé. Le bandeau sur son œil.",
 "Au pied du trône, Thor, assis sur une marche, son bras de bois sur les genoux. Il est là depuis des semaines. Le bandeau sur son œil."),
("Forge démonte déjà un panneau pour voir ce qu'il y a derrière. Shuri le regarde faire, les bras croisés.","Forge démonte déjà un panneau. Shuri le regarde faire, les bras croisés."),
]
for a,b in E: rep(a,b)
for f in files: open(f,'w').write(txt[f])
print('ok')
