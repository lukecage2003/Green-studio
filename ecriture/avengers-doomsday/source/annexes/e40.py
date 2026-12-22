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
("Cyclope tire et coupe le câble sous la citerne avant l'étincelle. Sam pousse la citerne vers le haut, loin des gens. Diablo apparaît au milieu de la foule, prend deux enfants, disparaît. Bucky retient une voiture qui allait rouler sur une poussette.",
 "Cyclope coupe le câble sous la citerne avant l'étincelle. Sam la pousse vers le haut, loin des gens. Diablo prend deux enfants et disparaît."),
("Steve est debout dans un couloir infini. Au bout, Charles, dans son fauteuil. Il est là sans être là. Le Blackbird ne l'a pas amené. Il est resté sur sa Terre, et sa voix a traversé le ciel.",
 "Steve est debout dans un couloir infini. Au bout, Charles, dans son fauteuil. Il est resté sur sa Terre ; seule sa voix a traversé le ciel."),
("Des milliers de gens dessus, à pied, des valises, des poussettes, des animaux.","Des milliers de gens dessus, avec des valises et des poussettes."),
("Des milliers de tentes sur les pelouses. Des files de gens qui sortent d'un portail géant au milieu de la Grande Pelouse, hagards, certains en pyjama, d'autres encore avec leur sac de courses.",
 "Des milliers de tentes sur les pelouses. Des files de gens sortent d'un portail géant, hagards, certains en pyjama."),
("Au milieu de tout ça, une table pliante. Derrière la table, PEGGY. Elle a un bloc-notes, un sifflet, et l'air de quelqu'un qui a déjà dirigé des choses plus difficiles.",
 "Au milieu, une table pliante. Derrière, PEGGY, un bloc-notes et un sifflet, l'air de quelqu'un qui a dirigé des choses plus difficiles."),
("Une petite église de quartier, dans une ville dont on ne connaît pas le nom. Diablo apparaît dans l'allée centrale, dans un nuage de fumée bleue. Une cinquantaine de personnes sont assises sur les bancs.",
 "Une petite église de quartier. Diablo apparaît dans l'allée centrale, dans un nuage de fumée bleue. Une cinquantaine de personnes sur les bancs."),
("Yelena lui pose une main sur le bras. Il la repousse. Puis il s'arrête. Il regarde les visages autour de lui. Bucky. Namor. Gambit. Diablo. Les Thunderbolts. Personne ne proteste.",
 "Yelena lui pose une main sur le bras. Il la repousse. Puis il s'arrête et regarde les visages autour de lui. Personne ne proteste."),
("— Gambit et Yelena ensemble. Gambit lance ses cartes, Yelena court sous les explosions. Trois couteaux glissent sur l'armure. Doom la saisit par le col et la lance vers Walker. Ils tombent ensemble.",
 "— Gambit lance ses cartes ; Yelena court sous les explosions. Doom la saisit au vol et la lance contre Walker."),
("Steve lâche le marteau et se jette sur lui, attrape le poignet de métal à deux mains, tire de toutes ses forces. Les doigts se desserrent, un par un.",
 "Steve lâche le marteau, attrape le poignet de métal à deux mains et tire. Les doigts se desserrent, un par un."),
("Ses anneaux filent. Le sorcier lève les mains : un bouclier de mandalas orange, qui tourne. Les anneaux rebondissent dessus.",
 "Ses anneaux filent. Le sorcier lève un bouclier de mandalas orange. Les anneaux rebondissent."),
("Il relance. Cette fois, les anneaux ne visent pas le bouclier. Ils passent dessous, en rasant le béton, remontent, et frappent le masque de plein fouet. Le métal se fend en deux et tombe.",
 "Il relance. Les anneaux passent sous le bouclier, remontent et frappent le masque. Le métal se fend et tombe."),
("Dans toute la tour, en même temps, chaque ampoule, chaque réacteur, chaque ascenseur s'allume à pleine puissance, comme Reed l'a demandé.",
 "Dans toute la tour, chaque ampoule, chaque réacteur s'allume à pleine puissance."),
("Le vent. Le ciel blanc. Au-dessus des nuages, des formes immenses commencent à se dessiner, translucides, géométriques, si grandes qu'on ne sait pas où elles commencent.",
 "Le vent. Le ciel blanc. Au-dessus des nuages, des formes immenses, translucides, géométriques, commencent à se dessiner."),
("Il lève la tête. À l'autre bout du hangar, Bob est assis par terre, tout seul, comme toujours. Une ombre minuscule tourne autour de ses doigts. Il la regarde comme on regarde un animal qui pourrait mordre.",
 "Il lève la tête. Au bout du hangar, Bob est assis par terre, seul. Une ombre minuscule tourne autour de ses doigts."),
("Tommy porte des lunettes bourrées d'électronique.\n",""),
]
for a,b in E: rep(a,b)
for f in files: open(f,'w').write(txt[f])
print('ok')
