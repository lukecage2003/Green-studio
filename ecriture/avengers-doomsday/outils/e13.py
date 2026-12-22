import os
R='/tmp/claude-0/s/561562004641/scratchpad/remix/'; os.chdir(R)
full=open('scenario.html').read(); cut=full.index('<div class="act">TROISIÈME ACTE</div>'); s=full[:cut]
a="une silhouette flotte seule, la cape immobile. MAGNETO."
assert s.count(a)==1; s=s.replace(a,"une silhouette flotte seule, la cape immobile. MAGNETO. Le casque sur la tête, cette fois.")
open('scenario.html','w').write(s+full[cut:])
def e4(f,pairs):
    t=open('e4/'+f).read()
    for a,b in pairs:
        assert t.count(a)==1,(f,a[:60],t.count(a)); t=t.replace(a,b)
    open('e4/'+f,'w').write(t)
OWEN='''= INT. LE CHÂTEAU DE PIERRE — UNE CHAMBRE — NUIT
Une pièce de pierre, sans fenêtre. Quelqu'un l'a remplie de couleurs : un tapis rouge, une lampe jaune, une radio verte. Au milieu, un banc de jardin, repeint du même vert écaillé que celui du carrefour gris.
OWEN est assis dessus. Rasé, maintenant. Il porte un vieux blouson trop propre. Il tient un sablier entre ses mains. Le sable s'est arrêté au milieu de sa chute, en l'air, immobile.
La porte s'ouvre. BANNER entre, les épaules courbées, des feuilles de calcul sous le bras, le bracelet de métal au poignet. Il s'arrête en voyant le banc.
@Owen: Il l'a fait repeindre. Le même vert. Je lui avais jamais dit la couleur.
@Banner: Il remarque tout.
@Owen: Ouais.
Banner s'assoit à l'autre bout du banc. Il regarde le sable arrêté.
@Owen: Je fais ça depuis que je suis petit. Je touche, et ça reste comme c'est. Ma mère disait que c'était un don. (un temps) C'est pas un don. C'est que je sais pas lâcher.
@Banner: Il y a des gens qui donneraient cher pour ça.
@Owen: Quand ils sont venus, chez moi, je tenais la main de Marsha. Tout devenait gris. Sauf elle. Tant que je la tenais, elle restait en couleur.
@Owen: Elle m'a demandé de lâcher. Ses parents habitaient en face. Elle voulait juste traverser la rue. Une minute.
Il fixe le sablier.
@Owen: J'ai lâché. Elle est devenue grise au milieu de la rue.
Banner ne dit rien. Il sait qu'il n'y a rien à dire.
@Owen: La seule fois de ma vie où j'ai lâché quelque chose.
@Owen: Vous, il vous a promis quoi ?
@Banner: Qu'il resterait un monde pour mon fils.
@Owen: Moi, Marsha. (un temps) Il tient ses promesses ?
Banner regarde les feuilles sous son bras. Un gant, dessiné, raturé, redessiné.
@Banner: Je ne sais pas. Mais c'est le seul qui en fait.
Owen repose le sablier sur le banc. Il retire ses mains. Le sable recommence à tomber.
'''
e4('a3.txt',[("@Cassie: Cent une, alors.\n= SÉRIE DE PLANS — LES SEMAINES","@Cassie: Cent une, alors.\n"+OWEN+"= SÉRIE DE PLANS — LES SEMAINES")])
e4('a4d.txt',[
 ("@Owen: Il m'a promis que je reverrais Marsha. Ma copine. Quand je lui tenais la main, elle restait en couleur, elle aussi. Et puis j'ai lâché.",
  "@Owen: Il m'a promis que je reverrais Marsha. (un temps) J'ai lâché sa main, une fois. Je lâcherai pas la sienne."),
 ("Red Guardian lui pose les mains sur les épaules.","Red Guardian, descendu du toit en courant, lui pose les mains sur les épaules."),
 ("forgée en Latvérie.","forgée dans le château de pierre."),
 ("les mêmes runes qu'en Latvérie,","les mêmes runes qu'au château,"),
 ("Owen est allongé dans l'herbe, endormi.","Owen est allongé dans l'herbe, endormi. Dans son sommeil, sa main serre une main qui n'est pas là."),
 ("@Shuri: (la voix cassée) Chez moi, c'était toi.\n",
  "@Shuri: (la voix cassée) Chez moi, c'était toi.\n"
  "@T'Challa: Tu avais trouvé ce qui me tuait. Tu m'as soigné. Deux ans plus tard, c'est moi qui t'ai enterrée.\n"),
 ("Il descend la rampe. Il pose son front contre le sien. Une seconde, pas plus. Il n'a pas le temps. Elle le sait. Elle a toujours su.\n",
  "Il descend la rampe. Il pose son front contre le sien. Une seconde, pas plus. Il n'a pas le temps. Elle le sait. Elle a toujours su.\n"
  "@Shuri: (tout bas) Un point bleu, sur ma carte. Une coque en vibranium, dans un univers qui mourait. Il s'est éteint neuf jours plus tard. J'ai cru…\n"
  "@T'Challa: On t'a vue, nous aussi. Un signal, très loin. Quelqu'un d'autre construisait un bateau. (un temps) Ça faisait moins seul.\n"
  "Shuri rit à travers ses larmes. C'étaient ses mots.\n"),
 ("Les statues grises au bord du monde. Et Doom, debout sur sa colline.",
  "Les statues grises au bord du monde. Et Doom, debout sur sa colline.\n"
  "Son regard revient sur l'homme endormi dans l'herbe. Owen bouge dans son sommeil. Doom tourne aussitôt la tête vers lui. T'Challa le voit. Il le note, comme on note la seule porte d'une pièce."),
])
print('ok')
