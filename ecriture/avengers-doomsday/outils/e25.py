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
("Une traînée de feu dans le noir. Johnny. Seul. Le module clignote sur sa poitrine. Il suit le battement, d'un univers mort à l'autre. Derrière lui, des sphères grises, éteintes, comme des lampions après la fête.\nPuis il freine.\nDevant lui, en cercle autour d'un univers encore vivant, des géants. Des armures de mille kilomètres, sans visage, immobiles depuis le début du temps. Les CÉLESTES. Ils tiennent la main au-dessus de la sphère, comme on protège une bougie du vent.",
 "Une traînée de feu dans le noir. Johnny, seul, suit le battement d'un univers mort à l'autre. Derrière lui, des sphères grises, comme des lampions après la fête.\nDevant lui, en cercle autour d'un univers encore vivant, des géants sans visage, hauts de mille kilomètres. Les CÉLESTES. La main tendue au-dessus de la sphère, comme on protège une bougie du vent."),
("Il se cache derrière un rocher qui flotte. Il baisse sa flamme jusqu'à n'être plus qu'une braise.\nLes formes arrivent. Géométriques. Translucides. Elles ne viennent de nulle part. Elles sont là, c'est tout.\nUn Céleste tourne la tête vers elles. Il lève le bras. De sa paume sort une lumière qui a allumé des soleils.\nLa lumière s'arrête à mi-chemin. Elle devient grise. Elle tombe en poussière.\nLe gris remonte le bras du Céleste. L'épaule. Le casque. Il ne crie pas : il n'a pas de bouche. Il se fend comme une statue, et ses morceaux s'éloignent dans le noir, très lentement.\nUn deuxième. Un troisième. Le cercle entier.\nLa sphère qu'ils protégeaient pâlit. Puis il n'y a plus rien.\nSur la poitrine de Johnny, le module enregistre le battement : un coup, puis un autre, régulier. Comme quelqu'un qui coche une liste.",
 "Il se cache derrière un rocher, sa flamme réduite à une braise.\nLes formes arrivent. Elles ne viennent de nulle part. Elles sont là.\nUn Céleste lève le bras. De sa paume sort une lumière qui a allumé des soleils. À mi-chemin, elle devient grise et tombe en poussière.\nLe gris remonte le bras du Céleste, puis le casque. Il se fend comme une statue. Un deuxième. Le cercle entier. La sphère pâlit, puis plus rien.\nSur la poitrine de Johnny, le module bat, régulier. Comme quelqu'un qui coche une liste."),
("Johnny vole plus lentement. Sa combinaison fume. Une mèche de ses cheveux est devenue blanche.\nDevant lui, une silhouette assise sur rien, plus grande que tout ce qu'il a vu. Trois visages sur une seule tête : l'un sévère, l'un doux, le troisième caché sous un voile. LE TRIBUNAL VIVANT. Autour de lui, des milliers de balances, avec un univers dans chaque plateau.\nLes formes l'entourent déjà.\nLe visage sévère parle. Sa voix fait vibrer la visière de Johnny.",
 "Johnny vole plus lentement. Sa combinaison fume. Une mèche de ses cheveux est devenue blanche.\nDevant lui, assis sur rien, un géant à trois visages : l'un sévère, l'un doux, le troisième sous un voile. LE TRIBUNAL VIVANT, entouré de balances, un univers dans chaque plateau. Les formes l'entourent déjà."),
("Les formes ne répondent pas. Les balances deviennent grises, une à une. Le visage doux se ferme. Le voile du troisième glisse : en dessous, il n'y a rien.\nLe Tribunal se défait comme un drap qu'on plie.\nPlus loin encore, une silhouette d'homme faite de nuit et d'étoiles, si grande que des galaxies tiennent dans sa poitrine. ÉTERNITÉ. Elle regarde les formes approcher. Elle ne se défend pas.\nLes étoiles de sa poitrine s'éteignent. Une par une. Sans bruit. Comme des fenêtres, le soir, dans une ville qui va dormir.\nDans le reflet de sa visière, Johnny regarde la dernière s'éteindre. Ses cheveux finissent de blanchir.",
 "Les balances grisent, une à une. Le voile du troisième visage glisse : dessous, il n'y a rien. Le Tribunal se défait comme un drap qu'on plie.\nPlus loin, une silhouette faite de nuit, des galaxies dans la poitrine. ÉTERNITÉ. Elle ne se défend pas. Ses étoiles s'éteignent une par une, comme des fenêtres le soir dans une ville qui va dormir.\nDans sa visière, Johnny voit ses cheveux finir de blanchir."),
("Sur un écran, la dernière étoile d'Éternité s'éteint.\nDoom ne détourne pas les yeux. Derrière la vitre, Banner a lâché son crayon.",
 "Sur un écran, la dernière étoile d'Éternité s'éteint. Derrière la vitre, Banner a lâché son crayon."),
("Doom ne répond pas. Il éteint l'écran. Dans le noir, ses gants brillent faiblement.","Doom ne répond pas. Il éteint l'écran."),
("@America: (à Reed, sans le regarder) Puisqu'on parle de portails. Kamar-Taj a perdu un anneau de transport il y a deux mois. Quelqu'un s'en est servi depuis. Plusieurs fois. En Latvérie.\n@Reed: (un temps) En Latvérie.\n@America: Et le dernier sorcier qui est parti de Kamar-Taj sans prévenir, c'est Strange. Une femme est venue le chercher. Personne ne l'a revu.\n",
 "@America: (à Reed, sans le regarder) Puisqu'on parle de portails. Kamar-Taj a perdu un anneau de transport il y a deux mois. Quelqu'un s'en est servi depuis. Plusieurs fois. En Latvérie.\n@Reed: (un temps) En Latvérie.\n"),
]
for a,b in E: rep(a,b)
for f in files: open(f,'w').write(txt[f])
print('ok',len(E))
