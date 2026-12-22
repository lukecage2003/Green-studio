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
# ---- STEVE ----
("J'ai fait du café. J'ai toujours su que quelqu'un finirait par venir.",
 "Entrez. J'ai fait du café. Ça fait onze ans que j'en fais une tasse de trop, au cas où."),
("Là d'où je viens, j'ai pris toutes les décisions. Et j'ai fini dans le mauvais univers. C'est ton bouclier. Et ce sera ta décision.",
 "La dernière fois que j'ai décidé pour tout le monde, je me suis réveillé dans le mauvais univers. Garde-le. Et garde ce qui va avec."),
("Tu verras. Il y en a toujours une. Celle que personne ne veut prendre.",
 "Tu la reconnaîtras. Ce sera le moment où ils te chercheront des yeux. Toi. Pas moi."),
("@Steve: Non, Reed. Tu construis une excuse. Le jour où elle existera, vous trouverez toujours une bonne raison de vous en servir.",
 "@Steve: Non, Reed. Une option, c'est une excuse qui attend son jour."),
("@Steve: Non. Tu crois savoir. C'est différent.",
 "@Steve: Non. Tu sais compter. C'est pas pareil."),
("@Steve: Vous étiez des nôtres.",
 "@Steve: Contre Thanos, c'est vous qui avez ouvert les portails. Je vous ai vu."),
("@Steve: Le vieil homme sur le banc avait raison, Sam. Ce bouclier est à toi. Ça veut dire que la décision aussi. Et la place aussi.",
 "@Steve: Le vieux sur le banc avait raison, Sam. Le bouclier, la décision, la place : ça va ensemble. On ne prend pas que le bouclier."),
# ---- DOOM / VICTOR ----
("Non, Reed. C'est ton obsession.",
 "Non, Reed. C'est ton vice. Tu le portes comme une vertu."),
("Tu veux un partenaire, Reed. Pas quelqu'un qui remet en question tes conclusions.",
 "Tu veux un assistant, Reed. Tu en as toujours voulu un. Moi, je voulais un égal."),
("Il arrive toujours.",
 "Ton père le croyait aussi. Il a fini par enfermer sa propre fille."),
("@Doom: Personne ne vient seul à la fin du monde.",
 "@Doom: Tu as tes amis, Reed. J'ai des gens utiles. C'est plus fiable."),
("@Doom: Quelqu'un doit l'être.",
 "@Doom: Quelqu'un doit éteindre la lumière. Toi, tu n'as jamais su quitter une pièce."),
("@Doom: Comme vous voulez.",
 "@Doom: Vous n'en avez aucun. Mais je vous écoute."),
("@Doom: Il t'a jugé. Je te l'avais dit : ce jour arrive toujours.",
 "@Doom: Il t'a jugé. Plus vite que je ne pensais."),
("@Doom: Ils fuient. Évidemment.",
 "@Doom: (aux sorcières) Un dieu qui recule. Retenez ça aussi."),
("@Doom: Je ne pouvais pas sauver votre monde. Personne ne le pouvait.",
 "@Doom: Votre monde était perdu avant que vous sachiez qu'il était malade."),
]
for a,b in E: rep(a,b)
for f in files: open(f,'w').write(txt[f])
print('ok')
