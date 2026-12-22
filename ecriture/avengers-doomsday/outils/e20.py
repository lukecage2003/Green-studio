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
("Ben pose sa grosse main de pierre sur le siège de Bob, vide. À côté, le siège de Thor, avec Stormbreaker attaché dessus.\nDeux places vides.\n",
 "Ben pose sa grosse main de pierre sur le siège de Bob, vide. À côté, le siège de Thor, avec Stormbreaker attaché dessus.\n"
 "Deux places vides.\n"
 "Un long silence. Personne ne sait quoi faire de ses mains.\n"
 "Sam sort la liste de sa poche. Il la retourne. Au dos, il n'y a rien. Il la regarde quand même.\n"
 "@Sam: Thor. Bob.\n"
 "Un temps. Puis Scott, sans lever les yeux.\n"
 "@Scott: Cassie Lang.\n"
 "@Johnny: Sue Storm.\n"
 "@Reed: Franklin Richards. (un temps) Quatre ans.\n"
 "@Ben: Les gamins de Yancy Street. J'ai jamais su leurs noms. (un temps) C'est ça le pire.\n"
 "@Shuri: Namor.\n"
 "@America: Shang-Chi.\n"
 "@Cyclope: Logan. Wade.\n"
 "@Sam: Steve Rogers. Peggy Carter. James Rogers. Bucky Barnes.\n"
 "Tout le monde se tourne vers Charles. Il a les yeux fermés.\n"
 "@Charles: Erik. (un temps) Et huit milliards d'autres. Je les ai tous entendus. (il rouvre les yeux) On a le temps. Je vais commencer.\n"),
]
for a,b in E: rep(a,b)
for f in files: open(f,'w').write(txt[f])
print('ok')
