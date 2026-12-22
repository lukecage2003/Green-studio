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
("Ceux de la liste commencent à descendre l'escalier de service, un par un. Tous, sauf Sam et Thor, qui montent sur le toit avec les autres. Cyclope porte Charles dans ses bras. Personne ne court. Shuri et Forge, partis les premiers, sont déjà sous la coque.",
 "Ceux de la liste descendent l'escalier de service, un par un, sauf Sam et Thor, qui montent sur le toit. Cyclope porte Charles. Personne ne court."),
("Rien, d'abord. Puis, autour de son poignet, un fil de lumière verte apparaît. Un deuxième autour du poignet de Peggy. Un troisième, minuscule, autour de celui de James.",
 "Autour de son poignet, un fil de lumière verte apparaît. Un autre autour de celui de Peggy. Un minuscule autour de celui de James."),
("Au-dessus d'eux, dans l'escalier de service, Ben s'arrête une seconde en voyant les fils disparaître. Il porte la main à sa tête pour retirer une casquette qu'il n'a plus. Le geste reste quand même. Puis il continue de descendre.",
 "Dans l'escalier, Ben voit les fils disparaître. Il porte la main à sa tête pour retirer une casquette qu'il n'a plus. Puis il continue de descendre."),
("Des racines jaillissent de la chaussée, s'enroulent autour du bus, le rattrapent à un mètre du sol et le reposent doucement sur ses quatre roues.",
 "Des racines jaillissent de la chaussée, rattrapent le bus à un mètre du sol et le reposent sur ses roues."),
]
for a,b in E: rep(a,b)
for f in files: open(f,'w').write(txt[f])
print('ok')
