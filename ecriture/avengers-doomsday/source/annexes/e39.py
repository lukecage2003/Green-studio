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
E=[("@Cassie: Cent une, alors.\n","""@Cassie: Cent une, alors.
Un klaxon dans la rue. Deux coups. Une vieille voiture s'arrête devant la clôture. Au volant, KAMALA KHAN. À côté d'elle, KATE BISHOP, un arc sur les genoux. À l'arrière, deux garçons qui se ressemblent sans se ressembler : BILLY et TOMMY. Tommy porte des lunettes bourrées d'électronique.
@Kamala: (par la fenêtre) Cassie ! On a un plan !
@Kate: On a un début de plan.
@Scott: C'est qui ?
@Cassie: Mes amis.
@Tommy: Une équipe.
@Kate: Sans nom.
Billy descend de la voiture. Il regarde Scott, sérieux.
@Billy: Quand tout ferme, je sais ouvrir. (un temps) Je ne la laisserai pas.
Scott regarde ce gamin. Il ne sait pas s'il doit le croire. Cassie embrasse son père sur le front et monte dans la voiture.
"""),
("Les formes, dans le ciel, pâlissent. Elles deviennent grises. Elles s'immobilisent.\n","""Les formes, dans le ciel, pâlissent. Elles deviennent grises. Elles s'immobilisent.
= EXT. SAN FRANCISCO — LE JARDIN DE CASSIE — CONTINU
Le ciel est blanc. La balançoire ne bouge plus. Dans l'herbe grise, cinq jeunes gens en cercle, main dans la main : Cassie, Kamala, Kate, Billy, Tommy. Sur les lunettes de Tommy, des chiffres tombent vers zéro.
Billy a les yeux fermés. Ses mains brillent de bleu.
@Tommy: Billy. On n'a plus le temps.
@Billy: Attends. (un temps) Je la sens.
@Kate: Qui ?
@Billy: Maman. (il ouvre les yeux ; ils sont bleus) Elle est avec lui. Dans le cercle. Il reste un fil.
@Kamala: Alors tire dessus.
Billy serre les mains. La lumière bleue monte et prend le cercle. Le blanc arrive sur le jardin. Les cinq disparaissent dedans. Partis, ou morts : on ne sait pas.
= EXT. WATCHTOWER — TOIT — CONTINU
"""),
]
for a,b in E: rep(a,b)
for f in files: open(f,'w').write(txt[f])
print('ok')
