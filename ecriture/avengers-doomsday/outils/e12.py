import os
R='/tmp/claude-0/s/561562004641/scratchpad/remix/'; os.chdir(R)
def A(t): return f'<p class="a">{t}</p>'
def D(n,t,p=None): return f'<div class="d"><span class="n">{n}</span>'+(f'<span class="p">({p})</span>' if p else '')+f'{t}</div>'
full=open('scenario.html').read(); cut=full.index('<div class="act">TROISIÈME ACTE</div>'); s=full[:cut]
def rp(a,b):
    global s
    assert s.count(a)==1,(a[:60],s.count(a)); s=s.replace(a,b)
# --- incohérences prologue / actes I-II
rp(D('Charles',"Et leur plan était bon. Il a lâché à la dernière minute."), D('Charles',"Et leur plan était bon. Il leur a manqué du temps. Nous ne leur en avons pas laissé."))
rp(A("Wolverine ne répond pas. Il avance vers le puits de forage."), A("Il avance vers le puits de forage."))
rp("PETER PARKER. Plus âgé. Le costume rapiécé, le masque à la main.","PETER PARKER. Le costume rapiécé, le masque à la main.")
rp(A("Il regarde la bombe sur le dos de Wolverine. Il comprend tout."), A("Peter regarde la bombe sur le dos de Wolverine. Il comprend tout."))
rp("Peggy prend quelques affaires, serre James contre elle et franchit le passage.","Steve tend James à Peggy. Elle prend quelques affaires, serre le bébé contre elle et franchit le passage.")
rp(D('Reed',"Votre univers est à des années-lumière de…"), D('Reed',"Votre univers n'est même pas sur nos cartes…"))
rp("Si ton Radeau part sans mon peuple","Si ton bateau part sans mon peuple")
rp(A("Thor ne repart pas. Il se retourne vers la citadelle, s'assoit sur la racine, Stormbreaker en travers des genoux. Tant que cet homme peut venir jusqu'ici, il ne laissera pas son frère seul. Il monte la garde."),
   A("Thor ne repart pas tout de suite. Il se retourne vers la citadelle, s'assoit sur la racine, Stormbreaker en travers des genoux. Tant que cet homme peut venir jusqu'ici, son frère n'est plus seul en sécurité. Il reviendra monter la garde."))
# --- Doom : le château, la Terre-828
rp(A("La main gantée. Des centaines d'écrans : des Terres qui se rapprochent, des racines qui s'éteignent, plus vite que tous les calculs de Reed. Doom les regarde l'une après l'autre."),
   A("La main gantée. Des centaines d'écrans : des Terres qui se rapprochent, des racines qui s'éteignent, plus vite que tous les calculs de Reed. Doom les regarde l'une après l'autre.")+"\n"+
   A("Sur un écran à part, une Terre rétro-futuriste. Des voitures volantes au-dessus d'une ville. TERRE-828. L'enregistrement date de quelques jours. Une autre Terre la touche. Une lumière blanche. Plus rien.")+"\n"+
   A("Doom relance l'enregistrement. Il le regarde encore jusqu'au bout. Sur la console, à côté de sa main, un fichu de femme, brodé à la main, brûlé sur un coin. Il pose deux doigts dessus.")+"\n"+
   D('Doom',"La Latvérie comptait onze millions d'âmes. Je les ai laissées derrière moi. Retenez le chiffre. Il faudra bien que quelqu'un s'en souvienne.","aux sorcières, sans se retourner")+"\n"+
   A("Il éteint l'écran. Il ne garde pas le fichu sur la console. Il le noue à son poignet, sous le gant."))
open('scenario.html','w').write(s+full[cut:])

def e4(f,pairs):
    t=open('e4/'+f).read()
    for a,b in pairs:
        assert t.count(a)==1,(f,a[:60],t.count(a)); t=t.replace(a,b)
    open('e4/'+f,'w').write(t)
e4('a3.txt',[
 ("Sue ne dit rien. Sa main se pose sur son ventre, puis remonte, comme si elle cherchait un enfant qui n'est pas dans la pièce.","Sue ne dit rien. Sa main cherche quelque chose sur la chaise vide à côté d'elle, comme un enfant qui n'est pas dans la pièce."),
 ("Thor s'en va. Steve referme la porte.","Thor s'en va. Il retourne au pied de l'arbre, monter la garde près de son frère. Steve referme la porte."),
 ("\nIl les recompte.\n","\n"),
])
e4('a4a.txt',[
 ("Il vous reste quatre heures.","Il vous reste trois heures."),
 ("\nLe BLACKBIRD.\n","\nUn BLACKBIRD. Le jumeau de celui qui n'est jamais revenu.\n"),
 ("tombe de dix mètres. Joaquin la rattrape au vol.","tombe de dix mètres. Bucky la rattrape d'un bras de métal."),
])
e4('a4b.txt',[
 ("Trois heures avant que les deux atmosphères se mélangent.","Deux heures avant que les deux atmosphères se mélangent."),
 ("@Le Fauve: Donc un million et demi, au mieux.","@Le Fauve: Donc à peine plus d'un million, au mieux."),
 ("@Reed: Où envoyer un million et demi de personnes ?","@Reed: Où envoyer un million de personnes ?"),
])
e4('a4c.txt',[
 ("Il y a deux semaines, il était parti.","Il y a un mois, il était parti."),
 ("pour un mort, pendant deux semaines.","pour un mort, pendant un mois."),
 ("@Sam: Il y a une place qui n'est pas écrite. La mienne. Je te la donne.","@Sam: La dernière ligne. La mienne. Je te la donne."),
])
e4('a4d.txt',[
 # labo : Doom offre une place, paie sa dette, pose la question des trois autres
 ("@Doom: Tu as toujours dit ça de tout ce que tu ne pouvais pas faire toi-même.\n",
  "@Doom: Tu as toujours dit ça de tout ce que tu ne pouvais pas faire toi-même.\n"
  "@Doom: (un temps, plus bas) Il y aura une place pour toi, dans ce monde. Pour Sue. Pour l'enfant.\n"
  "Pour la première fois de la nuit, Reed ne répond pas tout de suite.\n"
  "@Reed: Et les autres ?\n"
  "@Doom: Je ne peux pas porter tout le monde, Reed. Je ne suis pas toi.\n"
  "@Reed: (un long temps) Demande-le à Sue. Elle te dira non avant moi.\n"
  "@Doom: Elle l'a toujours dit avant toi.\n"
  "Un silence. Doom regarde ses propres mains, les gants que Banner a dessinés.\n"
  "@Doom: Tu m'as sorti du feu, une fois. Ce soir, je te laisse la vie. Nous sommes quittes.\n"),
 ("Doom sort, Owen derrière lui. Les deux sorciers masqués s'effacent dans le couloir.\n",
  "Il s'arrête à la porte, sans se retourner.\n"
  "@Doom: Une question. Ton vaisseau, quand tu as quitté notre Terre. Mes instruments ont compté cinq passagers. Vous étiez huit. Qui étaient les trois autres ?\n"
  "@Reed: Des passagers.\n"
  "@Doom: (un temps) Tu as toujours très mal menti, Reed.\n"
  "Doom sort, Owen derrière lui. Les deux sorciers masqués s'effacent dans le couloir.\n"),
 ("@Reed: Il m'a posé une seule question que je n'ai pas comprise. Qui étaient les trois autres,","@Reed: Il m'a posé une seule question. Qui étaient les trois autres,"),
 ("Steve, Yelena, Namor, Magneto, Bucky. Reed arrive en courant.","Steve, Yelena, Namor, Magneto, Bucky. Thor, assis contre le mur, la main posée sur Mjolnir. Reed arrive en courant."),
 ("Sam réfléchit trois secondes. Pas plus.\n","Sam réfléchit trois secondes. Pas plus. Steve fixe l'écran du toit.\n"),
 ("Les douze descendent l'escalier de service. Personne ne court. Shuri est déjà sous la coque.","Les douze commencent à descendre l'escalier de service, un par un. Personne ne court. Shuri et Forge, partis les premiers, sont déjà sous la coque."),
 ("À la porte de la coque, Ben porte la main à sa tête pour retirer une casquette qu'il n'a plus. Le geste reste quand même.",
  "Au-dessus d'eux, dans l'escalier de service, Ben s'arrête une seconde en voyant les fils disparaître. Il porte la main à sa tête pour retirer une casquette qu'il n'a plus. Le geste reste quand même. Puis il continue de descendre."),
 # toit : Owen et la mère de Doom
 ("@Doom: C'est parfait. Continue.\n",
  "@Doom: C'est parfait. Continue.\n"
  "@Owen: Moi, je vais revoir Marsha. (un temps) Et vous ? Vous allez revoir qui ?\n"
  "@Doom: Personne.\n"
  "@Owen: Tout le monde a quelqu'un.\n"
  "Doom ne répond pas tout de suite. Sous le gant, le fichu brûlé dépasse de son poignet.\n"
  "@Doom: Ma mère parlait aux morts. Les gens de mon village l'ont tuée pour ça. J'avais sept ans.\n"
  "@Owen: Vous allez la ramener ?\n"
  "@Doom: Non. Je vais faire un monde où ils n'auraient pas pu.\n"),
 ("@Doom: Je vous ai laissé la vie. Vous venez me la rendre ?","@Doom: Il vous reste quelques minutes. Vous venez les passer avec moi ?"),
 ("Une coque de bras orange. Ben.","Un bras de pierre orange. Ben."),
 ("@Shuri: (radio) Les douze sont dans l'escalier. Il nous faut deux minutes.","@Shuri: (radio) Ils sont presque tous en bas. Il nous faut encore deux minutes."),
 ("@Thor: (tout bas) J'ai laissé mourir un monde, ce matin. Tu as raison.","@Thor: (tout bas, au marteau) J'ai laissé mourir un monde. Tu as raison."),
 ("@Doom: Merci, Capitaine. Vous êtes le seul ici qui ne frappe pas un homme qui a peur. C'est pour cela que vous avez perdu.","@Doom: Merci, capitaine. Tu es le seul ici qui ne frappe pas un homme qui a peur. C'est pour cela que tu as perdu."),
 ("Il voit Sue, au fond du hangar, Franklin dans les bras.","Il voit Sue, près de la porte du hangar, Franklin dans les bras."),
 ("la tête entre ses mains gantées, comme quelqu'un de très fatigué.","la tête entre ses mains gantées, comme quelqu'un de très fatigué. À son poignet, le fichu brûlé de sa mère."),
])
print("ok")
