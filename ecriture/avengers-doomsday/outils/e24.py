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
d=txt['e4/a4d.txt']
i=d.index("Au centre, sur une colline, Doom.")
j=d.index("@T'Challa: (à Doom) Les coutures se voient.")+len("@T'Challa: (à Doom) Les coutures se voient.")
OLDPC=d[i:j]
NEWPC="""Au centre, sur une colline, Doom. Assis. Pas sur un trône : sur un rocher, la tête entre ses mains gantées, comme quelqu'un de très fatigué. À son poignet, le fichu brûlé de sa mère. Owen est allongé dans l'herbe, endormi. Dans son sommeil, sa main serre une main qui n'est pas là.
À côté du rocher, un carré de béton qui n'a rien à faire là : un morceau de toit, avec une antenne tordue. Planté dedans, debout, le manche vers le ciel, Mjolnir. Là où Steve l'a laissé. Doom ne le regarde pas.
Derrière lui, Strange et Clea. Les trois sorcières. Banner, immense, assis dans l'herbe comme un enfant fatigué.
Très loin, à l'horizon, au-delà de trois coutures, une étoile de lumière s'ouvre dans le ciel. Une seconde.
Strange lève deux doigts, sans que personne le voie. Un mandala orange, minuscule, passe devant l'étoile comme une main devant une lampe. La lumière disparaît.
Doom n'a pas levé la tête.
À l'écart, sur un rocher, une femme est assise de dos. Une robe rouge sombre. Autour de ses poignets, les mêmes runes qu'au château, qui brillent comme des chaînes. Elle n'a plus de poussière sur sa robe.
Elle tourne lentement la tête vers l'horizon.
WANDA MAXIMOFF. Ses yeux s'allument de rouge.
= EXT. UNE CITÉ DE TOMBEAUX — CONTINU
Une forêt noire. Entre les arbres, des tombeaux de pierre sculptés de panthères, à perte de vue. Pas un oiseau. Une ville faite pour les morts.
Une coque noire et argent tombe entre les arbres, casse des branches, glisse dans la mousse et s'arrête contre une statue de panthère.
La porte s'ouvre en grinçant. De la fumée. Puis une silhouette, qui sort en titubant, le bouclier au bras. Sam. Derrière lui, Reed. Puis Cyclope, qui porte dans ses bras un Charles Xavier de quarante ans. Puis Ben, qui porte dans ses deux mains de pierre la branche de Thor, comme on porte quelqu'un. Au bout de la branche, un bourgeon s'ouvre. Une feuille. Ben ne la voit pas.
Reed regarde autour de lui. Des tombeaux. Le silence.
@Ben: Super. On a atterri dans un cimetière.
Un deuxième bruit. Un autre vaisseau descend entre les arbres. Noir et violet, en vibranium, la proue taillée comme la tête d'un félin. Lui ne s'écrase pas : il se pose, comme s'il connaissait le chemin.
Shuri sort du Radeau en boitant. Elle reconnaît la coque : le point bleu de sa carte, celui qui s'était éteint.
La rampe s'abaisse. Un homme en armure noire descend et retire son masque. T'CHALLA. Plus âgé. Une cicatrice sur la joue. Vivant.
@T'Challa: Chez moi, c'est toi qui es partie la première.
@Shuri: (la voix cassée) Chez moi, c'était toi.
Il pose son front contre le sien. Une seconde. Puis il regarde les tombeaux. Les tombeaux ont l'air de le regarder aussi.
@T'Challa: (à Reed) Ici, il ne regarde jamais. Il ne croit pas aux morts.
Il ramasse une poignée de terre. Moitié terre rouge, moitié sable. Une ligne nette entre les deux, comme une couture.
@T'Challa: Et les coutures se voient."""
E=[
(OLDPC,NEWPC),
("Owen repose le sablier sur le banc. Il retire ses mains. Le sable recommence à tomber.\n",
"""Owen repose le sablier sur le banc. Il retire ses mains. Le sable recommence à tomber.
= EXT. AU-DELÀ DU DERNIER UNIVERS — HORS DE TOUT
Une traînée de feu dans le noir. Johnny. Seul. Le module clignote sur sa poitrine. Il suit le battement, d'un univers mort à l'autre. Derrière lui, des sphères grises, éteintes, comme des lampions après la fête.
Puis il freine.
Devant lui, en cercle autour d'un univers encore vivant, des géants. Des armures de mille kilomètres, sans visage, immobiles depuis le début du temps. Les CÉLESTES. Ils tiennent la main au-dessus de la sphère, comme on protège une bougie du vent.
@Johnny: (tout bas) Salut, les grands. Vous gardez quoi, là ?
Il se cache derrière un rocher qui flotte. Il baisse sa flamme jusqu'à n'être plus qu'une braise.
Les formes arrivent. Géométriques. Translucides. Elles ne viennent de nulle part. Elles sont là, c'est tout.
Un Céleste tourne la tête vers elles. Il lève le bras. De sa paume sort une lumière qui a allumé des soleils.
La lumière s'arrête à mi-chemin. Elle devient grise. Elle tombe en poussière.
Le gris remonte le bras du Céleste. L'épaule. Le casque. Il ne crie pas : il n'a pas de bouche. Il se fend comme une statue, et ses morceaux s'éloignent dans le noir, très lentement.
Un deuxième. Un troisième. Le cercle entier.
La sphère qu'ils protégeaient pâlit. Puis il n'y a plus rien.
Sur la poitrine de Johnny, le module enregistre le battement : un coup, puis un autre, régulier. Comme quelqu'un qui coche une liste.
@Johnny: Ok. (un temps) Ok, ok, ok.
Il repart. Plus loin. Dans le sens où il ne faudrait pas aller.
"""),
("Puis il disparaît, avec les deux derniers enfants.\n",
"""Puis il disparaît, avec les deux derniers enfants.
= EXT. LE BORD DE TOUT — HORS DE TOUT
Johnny vole plus lentement. Sa combinaison fume. Une mèche de ses cheveux est devenue blanche.
Devant lui, une silhouette assise sur rien, plus grande que tout ce qu'il a vu. Trois visages sur une seule tête : l'un sévère, l'un doux, le troisième caché sous un voile. LE TRIBUNAL VIVANT. Autour de lui, des milliers de balances, avec un univers dans chaque plateau.
Les formes l'entourent déjà.
Le visage sévère parle. Sa voix fait vibrer la visière de Johnny.
@Le Tribunal Vivant: Je juge tout ce qui existe. Qui vous juge, vous ?
Les formes ne répondent pas. Les balances deviennent grises, une à une. Le visage doux se ferme. Le voile du troisième glisse : en dessous, il n'y a rien.
Le Tribunal se défait comme un drap qu'on plie.
Plus loin encore, une silhouette d'homme faite de nuit et d'étoiles, si grande que des galaxies tiennent dans sa poitrine. ÉTERNITÉ. Elle regarde les formes approcher. Elle ne se défend pas.
Les étoiles de sa poitrine s'éteignent. Une par une. Sans bruit. Comme des fenêtres, le soir, dans une ville qui va dormir.
Dans le reflet de sa visière, Johnny regarde la dernière s'éteindre. Ses cheveux finissent de blanchir.
@Johnny: (un souffle) Même toi.
= INT. LE CHÂTEAU DE PIERRE — CONTINU
Sur un écran, la dernière étoile d'Éternité s'éteint.
Doom ne détourne pas les yeux. Derrière la vitre, Banner a lâché son crayon.
@Banner: C'était qui ?
@Doom: Éternité. (un temps) Il n'y a plus rien au-dessus de nous.
@Banner: Au-dessus de qui ?
Doom ne répond pas. Il éteint l'écran. Dans le noir, ses gants brillent faiblement.
"""),
("Johnny cherche ses mots. Il n'en trouve pas.\n@Johnny: Des formes. Plus grandes que des étoiles. Pas de visage. Elles ne bougeaient pas vraiment. C'était le monde qui partait, autour d'elles. La couleur d'abord. Puis le bruit. Puis le reste.\n@Ben: Des quoi ? Des dieux ?\n",
 "Johnny ferme les yeux.\n@Johnny: Les Célestes. Le Tribunal. Éternité. Ils les ont effacés comme le reste. Ils ne se sont même pas arrêtés.\n@Ben: Alors c'est quoi ? Des dieux plus gros ?\n"),
]
for a,b in E: rep(a,b)
for f in files: open(f,'w').write(txt[f])
print('ok',len(E))
