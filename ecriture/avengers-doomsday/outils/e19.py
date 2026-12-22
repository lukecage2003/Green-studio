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
L=txt['scenario.html'].split('\n')
def line(n): return L[n-1]+'\n'
def T(t): return f'<div class="d"><span class="n">Thor</span>{t}</div>\n'
E=[
# Peter
("Quand j'étais gamin, quelqu'un m'a dit qu'avec un grand pouvoir venaient de grandes responsabilités. Je croyais que ça voulait dire arrêter les méchants.",
 "Quand j'étais gamin, mon oncle m'a dit qu'avec un grand pouvoir venaient de grandes responsabilités."),
("C'est pas ça. Ça veut dire qu'on ne choisit pas qui on sauve. On ne dit pas « eux, oui » et « eux, non ». On sauve tout le monde. Ou on meurt en essayant.",
 "Il a jamais précisé envers qui. (un temps) Alors c'est envers tout le monde. Vous aussi."),
# Loki
("Parce que tu as passé ta vie à donner aux autres une chance de vivre. Il était temps que quelqu'un fasse la même chose pour toi.",
 "Parce que tu as rendu les pierres. Personne ne rend jamais rien. (un temps) Ça m'a intrigué."),
# Thor prayer
(line(848)+line(849)+line(850)+line(851)+line(852),
 T("Père… J'ai cru qu'être digne, c'était gagner. J'ai gagné beaucoup de batailles. J'ai perdu Asgard. J'ai perdu Mère. J'ai pleuré mon frère trois fois, et je viens de le retrouver enchaîné à un arbre.")
 +T("Je ne te demande pas d'être invincible. Je te demande de ne plus jamais arriver trop tard.")
 +T("S'il y a un prix, prends-le sur moi.")),
# Odin
("Tu as toujours cru que mon pouvoir faisait de moi le Père de Tout. Que régner, c'était le mériter.",
 "J'ai donné un œil pour savoir. Tu as donné le tien pour les autres."),
("Le pouvoir n'a jamais fait le roi. Ce sont les sacrifices qu'il accepte pour ceux qui ne pourront jamais le remercier.",
 "On m'a appelé le Père de Tout. Tu viens de faire ce que je n'ai jamais su faire."),
("Mais tu peux refuser d'arrêter d'essayer.",
 "Sauve ceux que tu peux. Et apprends le nom des autres."),
("Tu n'as pas reçu mon pouvoir pour devenir ce que j'étais. Tu l'as reçu pour devenir ce que tu es.",
 "Ne deviens pas moi, mon fils. Deviens ce que ta mère voyait quand tu dormais."),
# Dance
("@Peggy: Tu m'avais promis une danse, Steve Rogers. Il y a très longtemps. Dans un autre monde.\n@Steve: Je suis un peu en retard.\n",
 "@Peggy: Danse avec moi, Steve Rogers. Comme le premier soir.\n@Steve: Le premier soir, j'avais quatre ans de retard.\n"),
]
for a,b in E: rep(a,b)
for f in files: open(f,'w').write(txt[f])
print('ok')
