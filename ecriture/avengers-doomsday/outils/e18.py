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
("Il sert à survivre au moment où il ne restera rien.\n",
 "Il sert à survivre au moment où il ne restera rien.\n"
 "@Red Guardian: Comme Noé ! Avec les animaux !\n"
 "@Ben: On a déjà la Chose. C'est bon.\n"
 "@Reed: Noé avait une promesse : la terre reviendrait. Nous, on construit le bateau sans.\n"),
("Sa main cherche quelque chose sur la chaise vide à côté d'elle, comme un enfant qui n'est pas dans la pièce.",
 "Sa main se pose sur la chaise vide à côté d'elle, à la hauteur d'un enfant de quatre ans."),
("Il prend deux enfants par la main, disparaît, réapparaît, en reprend deux. Encore. Encore.\n",
 "Il prend deux enfants par la main, disparaît, réapparaît, en reprend deux. Encore. Encore.\n"
 "@Diablo: (essoufflé, entre deux sauts) Deux par deux. Noé avait un plus grand bateau.\n"),
("Des milliers de gens s'y engouffrent. Puis des dizaines de milliers.\n",
 "Des milliers de gens s'y engouffrent. Puis des dizaines de milliers.\n"
 "Au milieu de la foule, Diablo lève les yeux vers l'arc-en-ciel. Il se signe.\n"
 "@Diablo: (tout bas) Après le déluge, il y a eu un arc dans le ciel. Une promesse : plus jamais. (un temps) Cette fois, c'est un homme qui la tient à bout de bras.\n"),
("avant d'avoir le temps de me détester.\n",
 "avant d'avoir le temps de me détester.\n"
 "@Steve: Ma mère me lisait l'histoire de Noé, le soir. Je le trouvais chanceux. (un temps) J'avais jamais pensé à ceux qui frappaient contre la coque.\n"
 "@Sam: Merci. Ça m'aide beaucoup.\n"),
("@Doom: Non. Je vais faire un monde où ils n'auraient pas pu.\n",
 "@Doom: Non. Je vais faire un monde où ils n'auraient pas pu.\n"
 "@Owen: Comme Dieu ?\n"
 "@Doom: Dieu a pris sept jours, et il s'est trompé sur l'homme. J'aurai une nuit. Je ne me tromperai pas.\n"),
]
for a,b in E: rep(a,b)
for f in files: open(f,'w').write(txt[f])
print('ok')
