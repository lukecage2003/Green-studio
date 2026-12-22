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
("Il m'a donné onze ans où personne ne m'a trouvé. Ni la TVA, ni personne. Demande-lui",
 "Il m'a donné onze ans. La TVA ne m'a jamais trouvé. Demande-lui"),
("@Cyclope: La dernière fois, on a envoyé une bombe avant même de savoir qui vivait là-haut. On ne refera pas ça.",
 "@Cyclope: La dernière fois, on a envoyé une bombe pendant qu'ils cherchaient encore une solution. On ne refera pas ça."),
("@Cyclope: Je préfère savoir qui je tue.",
 "@Cyclope: Je préfère leur laisser le temps qu'on n'a pas laissé à Parker."),
("@Diablo: Pour vous aussi, Herr Doom.","@Diablo: Pour vous aussi, mein Herr."),
("@Steve: Onze ans. Personne ne m'a trouvé. (un temps)",
 "@Steve: Onze ans. Ni la TVA ni lui ne m'ont trouvé. (un temps)"),
("@Steve: Sam a fait une liste, lui aussi. Il a mis son nom en dernier. (un temps) Toi, tu as mis le tien en premier.",
 "@Steve: Chez moi, celui qui choisit se met en dernier. (un temps) Toi, tu t'es mis en premier."),
("Johnny la rattrape avant qu'elle tombe.",
 "Johnny tend le bras depuis son siège et la rattrape avant qu'elle tombe."),
("Les douze commencent à descendre l'escalier de service, un par un. Personne ne court.",
 "Ceux de la liste commencent à descendre l'escalier de service, un par un. Tous, sauf Sam et Thor, restés sur le toit. Cyclope porte Charles dans ses bras. Personne ne court."),
("@Sam: (radio) Les douze, on vous envoie le dernier. Thor, va. Va !",
 "@Sam: (radio) Le hangar, on vous envoie Thor. Je suis juste derrière. Thor, va. Va !"),
]
for a,b in E: rep(a,b)
for f in files: open(f,'w').write(txt[f])
print('ok')
