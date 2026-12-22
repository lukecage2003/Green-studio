import os
os.chdir('/tmp/claude-0/s/561562004641/scratchpad/remix/e4')
def ed(f,pairs):
    t=open(f).read()
    for a,b in pairs:
        assert t.count(a)==1,(f,t.count(a),a[:70]); t=t.replace(a,b)
    open(f,'w').write(t)

# ---------- ACT III
ed('a3.txt',[
("Peggy ne se retourne pas. Mais elle a arrêté de laver.\n",
"""Peggy ne se retourne pas. Mais elle a arrêté de laver.
On frappe. Steve ouvre. Thor, dans le couloir, trop grand pour la porte. La manche droite vide.
@Thor: Mon frère te répond.
@Steve: Entre.
@Thor: Non. C'est court. (un temps) Le fil ne se coupe pas. Il se donne. Une fois. À une seule chose. Ce que tu toucheras laissera sa trace ici, et partira sans elle.
@Steve: Et nous ?
@Thor: Tout le monde vous verra. Toi. Ta femme. Ton fils. (un temps) Il a dit que tu le ferais quand même. Que c'était pour ça qu'il t'avait caché.
Thor s'en va. Steve referme la porte. Il garde la main sur la poignée.
Derrière lui, Peggy s'essuie les mains. Elle a tout entendu.
@Peggy: Onze ans.
@Steve: Je sais.
@Peggy: Onze ans qu'on regarde par la fenêtre avant d'ouvrir. Que James n'a pas le droit d'être sur la photo de classe. (un temps) Donne-le, Steve.
@Steve: C'est le tien aussi. Et le sien.
@Peggy: Alors je te le donne. Qu'ils se cachent un peu, eux. On a fait notre part.
À l'évier, Bucky essuie le même verre depuis une minute.
"""),
("— Le hangar, la nuit. Reed seul sous la coque presque finie. Il compte les sièges. Douze.\n",
"""— Le hangar, la nuit. Reed seul sous la coque presque finie. Il compte les sièges. Douze.
= INT. WATCHTOWER — LABORATOIRE DE SHURI — NUIT
Shuri, seule, devant une carte du multivers. Des milliers de points gris. Un seul est bleu.
Reed entre, une tasse dans chaque main.
@Shuri: Viens voir.
@Reed: Qu'est-ce que c'est ?
@Shuri: Du vibranium. Beaucoup. En forme de coque. Dans un univers qui meurt dans neuf jours.
Reed pose les tasses.
@Reed: Quelqu'un d'autre construit un radeau.
@Shuri: Il n'y a qu'un endroit où on sait travailler le vibranium comme ça.
@Reed: Le Wakanda.
@Shuri: Un Wakanda.
@Reed: On ne peut pas les joindre. Pas à travers ça.
@Shuri: Je sais. Je voulais juste savoir que quelqu'un, ailleurs, avait eu la même idée que moi. (un temps) Ça fait moins seul.
= INT. WATCHTOWER — LABORATOIRE DE SHURI — NEUF JOURS PLUS TARD
Le point bleu clignote. Puis il s'éteint.
Shuri reste devant l'écran. Elle ne saura jamais s'il est parti, ou s'il est mort.
"""),
])

# ---------- ACT IV
ed('a4d.txt',[
("Il ne peut pas imaginer que j'aie accepté de perdre.\n",
"""Il ne peut pas imaginer que j'aie accepté de perdre.
@Reed: Il m'a posé une seule question que je n'ai pas comprise. Qui étaient les trois autres, dans notre vaisseau. Ses instruments ont compté cinq passagers. On était huit.
Tout le monde se tourne vers Steve.
@Steve: Loki.
"""),
("@Shuri: (radio, depuis le hangar) Et le Radeau, quand America l'ouvre, c'est un phare.",
 "@Shuri: (radio, depuis le hangar) Et le portail d'America, quand elle l'ouvre, c'est un phare."),
("@Forge: (radio) J'aime bien quand c'est mon problème.\n",
"""@Forge: (radio) J'aime bien quand c'est mon problème.
@Steve: Les lumières cachent le départ. Pas ce qui vient après. Quand il aura ce qu'il veut, il regardera partout. Il trouvera un bateau.
@Reed: Tu as mieux ?
@Steve: Onze ans. Personne ne m'a trouvé. (un temps) Il ne trouvera pas le Radeau non plus.
Reed le fixe. Il comprend avant que Steve ait fini.
@Reed: Le fil de Loki…
@Steve: Il se donne. Une fois. Le Radeau laissera sa trace ici, et il partira sans elle. Pour Victor, il mourra avec le reste.
@Shuri: (radio) Et vous ? Votre famille ?
@Steve: On nous verra. Ça m'est égal. Il n'y aura bientôt plus grand-chose à voir.
"""),
("= EXT. WATCHTOWER — TOIT — CONTINU\nLe vent. Le ciel blanc.",
"""= INT. WATCHTOWER — HANGAR — CONTINU
Les douze descendent l'escalier de service. Personne ne court. Shuri est déjà sous la coque.
Steve arrive par l'autre porte. Peggy derrière lui. James lui tient la main, en pyjama, une veste trop grande sur les épaules.
Steve s'arrête devant la coque noire et argent. Il regarde Peggy.
@Peggy: On en a parlé. Vas-y.
Steve pose sa paume à plat sur le métal.
Rien, d'abord. Puis, autour de son poignet, un fil de lumière verte apparaît. Un deuxième autour du poignet de Peggy. Un troisième, minuscule, autour de celui de James. Ils sont là depuis onze ans. Personne ne les avait jamais vus.
Les trois fils glissent. Ils quittent les poignets, coulent le long du bras de Steve et entrent dans la coque. Le métal bourdonne une seconde, comme un chat qu'on caresse.
Sur l'écran de Shuri, le Radeau vient de disparaître.
@Shuri: Il est là. Je le touche. Et mes capteurs me disent qu'il n'y a rien.
@Reed: (radio) Pour Victor, il n'y a plus rien.
James regarde son poignet. Il n'y a plus rien dessus. Il frissonne.
@James: Papa. J'ai froid.
@Steve: C'est normal. Tout le monde peut nous voir, maintenant.
@James: C'est grave ?
Steve s'accroupit devant lui.
@Steve: Non. Ça veut dire qu'on n'a plus besoin de se cacher.
À la porte de la coque, Ben porte la main à sa tête pour retirer une casquette qu'il n'a plus. Le geste reste quand même.
Peggy emmène James vers l'ascenseur. Steve monte l'escalier dans l'autre sens. Vers le toit.
= EXT. WATCHTOWER — TOIT — CONTINU
Le vent. Le ciel blanc."""),
("Doom se retourne à peine.\n@Doom: Je vous ai laissé la vie.",
"""Doom se retourne à peine.
Son regard passe sur eux, un par un, comme on compte. Il s'arrête sur Steve. Il reste sur Steve.
@Doom: Toi. Mes instruments ne t'ont jamais vu, capitaine. Et ce matin, te voilà. Allumé comme un phare.
@Steve: J'avais besoin de prendre l'air.
@Doom: Qu'est-ce que tu cachais ?
@Steve: Plus rien.
Doom le regarde encore une seconde. Il n'aime pas cette réponse. Il ne sait pas pourquoi.
@Doom: Je vous ai laissé la vie."""),
("@Reed: Ça ne suffit pas. Dès qu'America ouvre, il verra le Radeau.",
 "@Reed: Ça ne suffit pas. Le Radeau, il ne le voit plus. Mais dès qu'America ouvre, il verra la porte."),
("Sam, Steve, Bucky, Yelena, tous ceux qui sont encore sur le toit regardent sans pouvoir bouger.",
 "Steve, Bucky, Yelena, Walker, tous ceux qui sont encore sur le toit regardent sans pouvoir bouger."),
("@Doom: Mais il y aura un monde.\n",
"""@Doom: Mais il y aura un monde.
@Steve: Avec qui dedans ?
@Doom: Ceux que je choisirai.
@Steve: Sam a fait une liste, lui aussi. Il a mis son nom en dernier. (un temps) Toi, tu as mis le tien en premier.
Doom le regarde. Longtemps.
@Doom: Tu es le seul ici que je n'ai jamais vu venir, Rogers.
Steve ne répond pas. Devant un homme qui vient d'avaler des dieux, il tourne le dos. Il marche vers l'escalier. Il rentre chez lui.
"""),
("WANDA MAXIMOFF. Ses yeux s'allument de rouge.\n",
"""WANDA MAXIMOFF. Ses yeux s'allument de rouge.
Un deuxième bruit.
Plus loin, dans le ciel, une deuxième étoile s'ouvre.
Un autre vaisseau en tombe. Plus petit. Noir et violet, en vibranium, la proue taillée comme la tête d'un félin. Lui ne s'écrase pas : il se pose. Quelqu'un, à bord, sait piloter.
Doom tourne la tête. Deux. Il n'avait prévu ni l'un ni l'autre.
Shuri sort du Radeau en boitant. Elle voit la coque violette. Elle s'arrête net.
@Reed: (tout bas) Quand il ne reste qu'un monde, tout ce qui flotte dans le néant finit par tomber dessus.
La rampe s'abaisse. Une douzaine de silhouettes épuisées. Des Dora Milaje, lance à la main. Un vieil homme. Deux enfants qui se tiennent la main.
Devant eux, un homme en armure noire retire son masque.
T'CHALLA. Plus âgé. Une cicatrice lui barre la joue. Vivant.
Shuri ne bouge pas. Elle ne respire plus.
T'Challa la voit. Il s'arrête, lui aussi.
@T'Challa: Chez moi, c'est toi qui es partie la première.
@Shuri: (la voix cassée) Chez moi, c'était toi.
Il descend la rampe. Il pose son front contre le sien. Une seconde, pas plus. Il n'a pas le temps. Elle le sait. Elle a toujours su.
Puis il relève la tête, et il regarde tout. Les dix rescapés. Ben et l'épée. Le géant assis dans l'herbe. Les trois sorcières. La femme en rouge. Les statues grises au bord du monde. Et Doom, debout sur sa colline.
@T'Challa: Combien êtes-vous ?
@Sam: Dix.
@T'Challa: (un regard vers les siens) Treize.
Doom ne descend pas de sa colline. Il regarde T'Challa. T'Challa le regarde. Deux rois. Un seul est assis par terre depuis le début.
T'Challa s'accroupit. Il prend une poignée de terre. Moitié terre rouge du Wakanda, moitié sable d'un désert qui n'a rien à faire là. Une ligne nette entre les deux, comme une couture.
Il laisse le sable couler entre ses doigts.
@T'Challa: Il a recousu le monde avec des morceaux.
Il lève les yeux vers Doom.
@T'Challa: Les coutures se voient.
"""),
])
print('e4 ok')
