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
def D(n,t,p=None):
    return f'<div class="d"><span class="n">{n}</span>'+(f'<span class="p">({p})</span>' if p else '')+t+'</div>'
def A(t): return f'<p class="a">{t}</p>'
E=[
# ---------- ACTE II : Odin, Stormbreaker devient le bras ----------
('<p class="a">Il ne retrouve ni son œil, ni son bras. Le sacrifice reste.</p>',
 A("Il ne retrouve ni son œil, ni son bras. Le sacrifice reste.")+"\n"+
 D("Thor","Père. Je ne pourrai plus jamais tenir une hache.")+"\n"+
 A("Odin baisse les yeux vers Stormbreaker, posée sur la pierre. Vers son manche.")+"\n"+
 D("Odin","Regarde de quoi il est fait.")+"\n"+
 A("Thor regarde. Le manche n'est pas du métal. C'est du bois. Une branche vivante, qu'un ami a arrachée de son propre corps, au cœur d'une étoile mourante, pour que la hache existe.")+"\n"+
 D("Thor","Groot. Il s'est coupé le bras pour me le donner.")+"\n"+
 D("Odin","Le bois se souvient d'avoir été un bras. Et ici, au pied de l'arbre de tous les mondes, le bois est chez lui.")),
('<p class="a">Thor se relève. Il regarde le monde d\'un seul œil, comme Odin avant lui. Il tend sa main restante. Stormbreaker se soulève de la pierre et vient s\'y loger. Mjolnir monte à son tour et reste suspendu à côté de lui, porté par la Force d\'Odin.</p>',
 A("Thor se relève. Il regarde le monde d'un seul œil, comme Odin avant lui.")+"\n"+
 A("Stormbreaker se soulève de la pierre. Le manche vient se poser contre son épaule, là où il n'y a plus rien. Le bois prend racine dans la chair. Il pousse, se tresse, devient un bras : une épaule d'écorce, un coude de nœuds, des doigts de branches refermés sur le manche. Au bout, la lame de Stormbreaker, que cette main ne lâchera plus jamais.")+"\n"+
 A("Thor plie ses doigts de bois. Ils obéissent.")+"\n"+
 D("Thor","Merci, mon ami.","un souffle")+"\n"+
 A("Mjolnir monte à son tour et reste suspendu à côté de lui, porté par la Force d'Odin.")),
("Thor entre. Les runes. La manche vide. Un bandeau","Thor entre. Les runes. Un bras de bois et d'écorce, la hache au bout. Un bandeau"),
('<div class="d"><span class="n">Loki</span><span class="p">(regarde le bras manquant, puis son visage)</span>',
 D("Loki","Et ce bras ?")+"\n"+D("Thor","Un ami me l'a prêté. Deux fois.")+"\n"+'<div class="d"><span class="n">Loki</span><span class="p">(regarde le bras de bois, puis son visage)</span>'),
("Il observe les runes, la manche vide.","Il observe les runes, le bras de bois."),
("Le jour où le tien te refusera, celui-ci t'attendra.","Le jour où ce bras te refusera, celui-ci t'attendra."),
("s'assoit sur la racine, Stormbreaker en travers des genoux.","s'assoit sur la racine, son bras de bois en travers des genoux, la lame posée contre l'écorce."),
# ---------- ACTE III : Mjolnir confié à Steve ----------
("Thor, dans le couloir, trop grand pour la porte. La manche droite vide.",
 "Thor, dans le couloir, trop grand pour la porte. Son bras droit est en bois, la hache au bout ; il la tient baissée pour ne pas rayer le mur."),
("Thor s'en va. Il retourne au pied de l'arbre, monter la garde près de son frère. Steve referme la porte. Il garde la main sur la poignée.",
 "Thor décroche Mjolnir de sa ceinture. Il le tend à Steve, par-dessus le seuil.\n@Thor: Depuis Jane, il n'est jamais vraiment revenu vers moi. Il cherchait quelqu'un. (un temps) Il t'a déjà choisi une fois.\n@Steve: Je ne m'en servirai pas contre des gens.\n@Thor: Alors garde-le pour ce qui n'en est pas.\nThor s'en va. Il retourne au pied de l'arbre, monter la garde près de son frère. Steve referme la porte. Il garde la main sur la poignée. Dans l'autre, le marteau d'un dieu."),
# ---------- ACTE IV ----------
("Steve, sans bouclier, sans casque, porte un enfant sous chaque bras.","Steve, sans bouclier, sans casque, sans le marteau resté dans la cuisine, porte un enfant sous chaque bras."),
("Au pied du trône, Thor, assis sur une marche, Stormbreaker sur les genoux. Il est là depuis des semaines. Il ne s'est pas rasé. Le bandeau sur son œil, la manche vide.",
 "Au pied du trône, Thor, assis sur une marche, son bras de bois posé sur les genoux. Il est là depuis des semaines. Il ne s'est pas rasé. Le bandeau sur son œil. Sur l'écorce, la mousse a commencé à pousser."),
("Le bus scolaire tombe. Thor tend son unique main. Mjolnir file de nulle part, frappe le dessous du bus, le retient. Le bus redescend doucement sur ses quatre roues.",
 "Le bus scolaire tombe. Thor plante son bras de bois dans le bitume. Des racines jaillissent de la chaussée, s'enroulent autour du bus, le rattrapent à un mètre du sol et le reposent doucement sur ses quatre roues."),
("Thor lève Stormbreaker vers le ciel. Mjolnir tourne autour de lui, seul, comme une lune. La Force d'Odin passe dans son corps : ses veines s'allument, l'orbite vide sous le bandeau brille à travers le tissu.",
 "Thor lève Stormbreaker vers le ciel. La Force d'Odin passe dans son corps : ses veines s'allument, l'écorce de son bras brille de l'intérieur, l'orbite vide sous le bandeau brille à travers le tissu."),
("Quand Thor baisse enfin les bras, il tombe face contre le bitume. Mjolnir tombe à côté de lui.",
 "Quand Thor baisse enfin les bras, il tombe face contre le bitume. Son bras de bois craque sur le sol."),
# Magneto : le Kaddish
("Il tend la main vers le bas. Il ferme les yeux. Il sent le métal d'une planète entière. Ses villes vides. Ses ponts. Ses voitures abandonnées. Le cylindre, sous le manoir.\n@Magneto: (pour lui seul) Pas une de plus.\n",
 "Il tend la main vers le bas. Il ferme les yeux. Il sent le métal d'une planète entière. Ses villes vides. Ses ponts. Ses voitures abandonnées. Le cylindre, sous le manoir.\n"
 "Et, quelque part en Pologne, une vieille grille de fer, rouillée, que personne n'a jamais fondue. Ses doigts tremblent.\n"
 "@Magneto: (pour lui seul) J'avais quatorze ans. Ils ont fermé cette grille entre ma mère et moi. J'ai tordu le métal. Pas assez.\n"
 "Un temps.\n"
 "@Magneto: Pour dire le Kaddish, il faut être dix. Ce jour-là, il ne restait personne pour le dire.\n"
 "Ses lèvres bougent. Les mots reviennent, ceux d'un garçon de quatorze ans.\n"
 "@Magneto: Yitgadal v'yitkadash sh'mé rabba…\n"
 "Il dit la prière des morts jusqu'au bout. Seul. Pour des milliards de gens qui n'auront personne pour la dire. La dernière phrase, il la dit plus lentement.\n"
 "@Magneto: Celui qui fait la paix dans les hauteurs… qu'Il la fasse sur nous.\n"
 "Il regarde autour de lui. Il est dans les hauteurs. Il n'y a personne d'autre.\n"
 "@Magneto: Pas une de plus.\n"),
# ops : redites coupées
("Steve, Yelena, Namor, Magneto, Bucky. Thor, assis contre le mur, la main posée sur Mjolnir. Reed arrive en courant.",
 "Steve, Yelena, Namor, Magneto, Bucky. Thor, assis contre le mur, son bras de bois en travers des genoux. Reed arrive en courant."),
("@Reed: Il n'en a pas parlé. Victor parle toujours de ce qu'il sait. Il s'attend à ce que j'essaie de sauver tout le monde. Il ne cherche pas un bateau de douze places. Il ne peut pas imaginer que j'aie accepté de perdre.\n@Reed: Il m'a posé une seule question. Qui étaient les trois autres, dans notre vaisseau. Ses instruments ont compté cinq passagers. Mais il a pesé le vaisseau. On était huit.\nTout le monde se tourne vers Steve.\n@Steve: Loki.\n",
 "@Reed: Victor parle toujours de ce qu'il sait. Il s'attend à ce que j'essaie de sauver tout le monde. Il ne peut pas imaginer que j'aie accepté de perdre.\n"),
("Peggy emmène James vers l'ascenseur. Steve monte l'escalier dans l'autre sens. Vers le toit.",
 "Peggy emmène James vers l'ascenseur. Steve monte l'escalier dans l'autre sens. Vers le toit. Il s'arrête une seconde dans la cuisine. Mjolnir est sur la table, à côté des assiettes. Il le prend."),
# toit : structure et horloge
("@Doom: Vous n'en avez aucun. Mais je vous écoute.\nIl lève la main.\n",
 "@Doom: Vous n'en avez aucun. Mais je vous écoute.\n@Shuri: (radio, tout bas) Il nous faut vingt minutes. Pas une de moins.\nIl lève la main.\n"),
("— Shang-Chi lance ses anneaux. Ils filent, s'enroulent autour de Doom. Doom prononce un mot. Les anneaux s'arrêtent dans l'air, tremblent, puis repartent vers Shang-Chi, qui les rattrape de justesse.\n@Doom: Des anneaux qui parlent à ce qui est au-delà. Je les ai entendus aussi.\n",""),
("— Gambit et Yelena ensemble. Gambit lance une poignée de cartes, Yelena court sous les explosions. Elle arrive au contact. Un couteau, deux, trois. Ils glissent sur l'armure. Doom la saisit par le col et la lance vers Walker. Ils tombent ensemble.\n@Walker: (sous Yelena) On progresse.\n",""),
("@Doom: Le fantôme de Loki. Pourquoi es-tu encore là, Rogers ?\n@Steve: Parce que vous êtes encore là.\n",
 "@Doom: Le fantôme de Loki. Pourquoi es-tu encore là, Rogers ?\n@Steve: Parce que vous êtes encore là.\n"
 "Il lance Mjolnir. Le marteau traverse le cercle de runes comme s'il n'existait pas. Doom lève la main par réflexe et l'attrape.\n"
 "Le marteau l'entraîne. Son bras plie. Son genou touche le béton. Pour la première fois, Doom est à genoux, la main clouée au sol sous un marteau qu'il ne peut pas soulever.\n"
 "@Doom: (les dents serrées) Un marteau qui juge. Une superstition d'Asgard.\n"
 "@Steve: Alors pourquoi vous êtes à genoux ?\n"
 "Steve tend la main. Mjolnir s'arrache de la paume de Doom et revient dans la sienne. Doom se relève lentement. Il regarde son gant vide. Il ne dit rien.\n"),
("@Sam: (radio) Joaquin, côté est. Shang-Chi, reste à sa gauche. Yelena, recommence dans trente secondes, même si ça ne sert à rien. Surtout si ça ne sert à rien.\n@Yelena: (radio) C'est mon genre d'ordre.\n",
 "@Sam: (radio) Joaquin, côté est. Shang-Chi, reste à sa gauche. Gambit, Yelena, dans trente secondes. Même si ça ne sert à rien. Surtout si ça ne sert à rien.\n@Yelena: (radio) C'est mon genre d'ordre.\n"
 "— Gambit et Yelena ensemble. Gambit lance une poignée de cartes, Yelena court sous les explosions. Elle arrive au contact. Un couteau, deux, trois. Ils glissent sur l'armure. Doom la saisit par le col et la lance vers Walker. Ils tombent ensemble.\n@Walker: (sous Yelena) On progresse.\n"),
("Il ne regarde plus la façade nord.\n","Il ne regarde plus la façade nord.\n@Shuri: (radio) La moitié est en bas. Dix minutes.\n"),
("Bucky tombe à genoux, étouffé par sa propre main. Steve se jette sur lui,","Bucky tombe à genoux, étouffé par sa propre main. Steve lâche le marteau et se jette sur lui,"),
# frappe de Thor
("Thor fait un pas en avant. Il lève Stormbreaker. Ce qu'il reste de la Force d'Odin remonte dans son bras, faiblement, comme une braise qu'on souffle. Mjolnir tourne autour de lui une dernière fois.",
 "Thor fait un pas en avant. Il lève son bras de bois. Ce qu'il reste de la Force d'Odin remonte dans l'écorce, faiblement, comme une braise qu'on souffle. Au bout, la lame de Stormbreaker s'allume."),
("Thor tombe à genoux. Plus rien ne brille en lui. Mjolnir tombe à côté, lourd, ordinaire.\nThor tend la main. Il referme les doigts sur le manche. Il tire. Mjolnir ne bouge pas.\nIl tire encore. Rien. Le marteau reste collé au béton, comme s'il pesait une planète.\nThor le fixe de son seul œil. Il ne comprend pas. Puis il comprend.\n@Thor: (tout bas, au marteau) J'ai laissé mourir un monde. Tu as raison.\n@Doom: Il t'a jugé. Plus vite que je ne pensais.\n",
 "Thor tombe à genoux. Plus rien ne brille en lui. Son bras de bois craque, grisonne, se fend comme une branche morte. La lame de Stormbreaker s'éteint.\n"
 "Il essaie de lever le bras. Le bois ne répond plus. Il pèse comme un tronc.\n"
 "Thor le fixe de son seul œil. Il ne comprend pas. Puis il comprend.\n"
 "@Thor: (tout bas) J'ai laissé mourir un monde, Père. Tu as raison.\n"
 "@Doom: Ton bras t'a jugé. Plus vite que je ne pensais.\n"),
("@Doom: L'autre t'attend.","@Doom: Je te l'avais dit. Celui-ci t'attend."),
("s'appuyant sur Stormbreaker comme sur une canne.","son bras mort traînant sur le béton."),
# hangar
("Thor détache sa sangle. Il pose Stormbreaker sur son siège, avec soin, comme on couche un enfant, et serre la sangle par-dessus.",
 "Thor détache sa sangle. De sa main de chair, il casse une petite branche au bout de son bras mort. Il la pose sur son siège, avec soin, comme on couche un enfant, et serre la sangle par-dessus."),
("Il serre la main unique de Thor. Longtemps.","Il serre la main de Thor, celle qui est encore de chair. Longtemps."),
("@Thor: Construis-leur quelque chose, Sam. Un endroit où mon frère pourra venir, un jour.",
 "@Thor: Construis-leur quelque chose, Sam. (il montre la branche) Et plante ça. Il faudra un arbre, là-bas, pour que mon frère puisse venir un jour."),
# toit final
("Thor marche jusqu'à Mjolnir, toujours là où il est tombé. Il referme la main sur le manche. Il tire. Rien.\n@Doom: (sans se retourner) Toujours pas.\n",
 "Steve s'avance. Il tend Mjolnir à Thor.\n@Steve: Prends-le.\n@Thor: Non. Il est où il doit être. (un temps) Toi, tu restes en bas. Tu auras encore besoin de te battre.\n@Doom: (sans se retourner) Ton bras est mort, fils d'Odin. Tu n'as plus rien à tenir.\n"),
("Thor s'agenouille. Il referme la main sur le manche noir. Il tire.","Thor s'agenouille. Il referme sa main de chair sur le manche noir. Il tire."),
("Il se relève et tend la main, sans regarder. Mjolnir s'arrache du béton et vient se loger dans sa paume, dans un coup de tonnerre qui fait trembler toute la ville.",
 "Il rit encore. Et dans le bois mort de son bras, quelque chose craque. Pas une fissure : un bourgeon. Une feuille sort de l'écorce grise. Verte. Puis une autre. Le bois reprend sa couleur, de l'épaule jusqu'aux doigts. Les doigts se referment. Au bout, la lame de Stormbreaker se rallume, dans un coup de tonnerre qui fait trembler toute la ville."),
("Ce n'est plus la Force d'Odin : c'est Mjolnir, qui l'a jugé digne, et sa propre vie, qu'il brûle d'un seul coup.",
 "Ce n'est plus la Force d'Odin : c'est son bras vivant, qui l'a jugé digne, et sa propre vie, qu'il brûle d'un seul coup."),
("Très haut, un point rouge tombe à travers les nuages, en feu. Mjolnir. Il traverse le ciel et se plante dans le toit de la Watchtower, à un mètre de Steve. Un cratère.\nSteve le regarde. Il pose la main sur le manche. Il pourrait le soulever. Il ne le fait pas.\n",
 "Très haut, quelque chose descend à travers les nuages. Lentement. Une feuille. Verte. La dernière couleur du ciel.\nElle se pose sur le toit, aux pieds de Steve. Il la ramasse. Il la glisse dans la poche de sa chemise.\n"),
("Banner en dernier. Il se retourne une seconde vers Mjolnir, planté dans le toit. Puis il baisse les yeux.",
 "Banner en dernier. Il se retourne une seconde vers Steve, Mjolnir à la main. Puis il baisse les yeux."),
("Steve ne répond pas. Devant un homme qui vient d'avaler des dieux, il tourne le dos.",
 "Steve ne répond pas. Il pose Mjolnir sur le béton, debout, le manche vers le ciel. Devant un homme qui vient d'avaler des dieux, il tourne le dos."),
("le siège de Thor, avec Stormbreaker attaché dessus.","le siège de Thor, avec la petite branche attachée dessus."),
("Puis Ben, qui porte Stormbreaker dans ses deux bras, comme on porte quelqu'un.","Puis Ben, qui porte dans ses deux mains de pierre la branche de Thor, comme on porte quelqu'un."),
]
for a,b in E: rep(a,b)
for f in files: open(f,'w').write(txt[f])
print('ok',len(E))
