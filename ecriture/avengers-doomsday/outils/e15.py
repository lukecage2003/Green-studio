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
("Chez moi, on a perdu la moitié de l'univers. On l'a ramenée. Pour ça, on a dû emprunter des pierres dans le passé. Quelqu'un devait les rendre.",
 "Chez moi, on a perdu la moitié de l'univers. On est allés la rechercher. Pour ça, on a emprunté des pierres au passé. Il fallait les rendre."),
("J'ai rendu la dernière. Après, j'avais le choix de rentrer. J'ai choisi de rester. 1949. Auprès d'une femme qui m'attendait.",
 "J'ai rendu la dernière. Et je ne suis pas rentré. 1949. Il y avait une femme qui m'attendait."),
("Écoute-moi. Je ne vais pas te mentir. Il y a un problème. Un gros. Mais il y a des gens très intelligents qui cherchent. Et moi, je les aide.",
 "Il y a un problème. Un gros. Des gens très intelligents cherchent une solution. Moi, je leur apporte le café. (un temps) Et je pose des questions bêtes. Des fois, ça les aide."),
("Après, je me suis relevé.","Après, il y avait toujours un copain pour me ramasser."),
("Pas encore. Chez moi, il y a des gens. Des gens qui ont déjà sauvé tout un univers. Ils ne vous laisseront pas tomber.",
 "Pas encore. Chez moi, il y a des gens qui ont perdu la moitié de l'univers, et qui sont allés la rechercher. Un monde de plus ne leur fera pas peur."),
("@Steve: Vous êtes en train de construire une arme pour tuer des milliards de gens.",
 "@Steve: Chez moi, on a déjà construit ça. Trois porte-avions, pour éliminer les gens avant qu'ils deviennent dangereux. Ça partait d'une très bonne intention, aussi."),
("@Steve: Non. Mais c'était mieux que rien.",
 "@Steve: Non. Mais ce soir, il y a des gens qui vont dormir sous une tente au lieu de mourir. Je prends."),
# ---- DOOM ----
("Peut-être. Mais tu cherches une solution qui ne demande aucun sacrifice.",
 "Peut-être. Mais tu cherches une solution gratuite. Il n'y en a jamais eu."),
("Le fils d'Odin. Je me demandais quand tu finirais par apparaître.","Le fils d'Odin. On t'entend arriver depuis trois univers."),
("Tu connais mon père ?","Et toi, on ne t'entend pas du tout. Qui es-tu ?"),
("Je connais son héritage. Et je sais ce que les hommes font quand ils héritent d'un pouvoir qu'ils ne comprennent pas.",
 "Quelqu'un qui a étudié l'héritage de ton père. Et ce que les fils font d'un pouvoir qu'ils ne comprennent pas."),
("Que l'impossible cesse d'être une excuse.","Qu'un de nous deux regarde la fin en face."),
("C'est pour cela que tu as toujours échoué, et que tu échoueras encore.","Et ce soir encore, tu n'en sauveras aucun."),
("@Doom: Deux hommes d'un autre siècle. Vous n'avez pas changé. Vous vous relevez toujours l'un pour l'autre. Et vous perdez toujours.\n@Steve: (haletant) On a l'habitude.",
 "@Doom: Deux hommes d'un autre siècle, qui se ramassent l'un l'autre dans une ruelle de Brooklyn. Le monde finit, et vous en êtes encore là.\n@Steve: (haletant) On gagnait, des fois."),
("@Doom: Mais il y aura un monde.","@Doom: Mais il y aura un monde. C'est plus que ce que vous allez laisser."),
# ---- CHARLES RAJEUNI ----
("Scott installe les régulateurs, un par un, en vérifiant trois fois.","Scott installe les régulateurs, un sous chaque siège, en vérifiant trois fois."),
("Charles se penche vers elle, depuis son siège.\n",
 "Charles détache sa sangle. Il se penche hors de son siège, vers elle. Hors de la protection des régulateurs.\n"
 "@Scott: Professeur ! Les régulateurs ne protègent que les sièges !\n"
 "Charles ne l'écoute pas. Il pose deux doigts sur la tempe d'America.\n"),
("@America: (les yeux fermés, en larmes) Merci, le prof.\n",
 "Autour de Charles, l'air se trouble. Une lumière rouge et bleue le traverse par vagues. Ses cheveux blanchissent, repoussent, foncent. Ses mains se rident, puis se lissent. Scott a déjà vu ça une fois, dans une camionnette.\n"
 "@Scott: (tout bas) Non, non, non…\n"
 "Il attrape Charles par le col et le ramène dans son siège. Le régulateur se referme sur lui. La lumière s'éteint.\n"
 "Dans le siège, un homme de quarante ans. Les cheveux bruns. Le visage lisse. Les mêmes yeux.\n"
 "Charles regarde ses mains. Elles ne tremblent plus.\n"
 "@America: (les yeux fermés, en larmes) Merci, le prof.\n"
 "Elle ouvre les yeux. Elle le voit.\n"
 "@America: …C'est qui, lui ?\n"
 "@Scott: (à bout de souffle) Le prof. Avec quarante ans de moins. Je peux expliquer. Enfin, non.\n"
 "@Charles: (il touche son visage) J'avais oublié cet homme-là. (un temps) Il faisait beaucoup d'erreurs.\n"),
("Puis Ben, qui porte Stormbreaker","Puis Cyclope, qui porte dans ses bras un Charles Xavier de quarante ans. Puis Ben, qui porte Stormbreaker"),
]
for a,b in E: rep(a,b)
for f in files: open(f,'w').write(txt[f])
print('ok')
