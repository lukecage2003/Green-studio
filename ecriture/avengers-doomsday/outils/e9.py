import re,os
os.chdir('/tmp/claude-0/s/561562004641/scratchpad/remix')
full=open('scenario.html').read()
cut=full.index('<div class="act">TROISIÈME ACTE</div>')
s,tail=full[:cut],full[cut:]
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
def A(x): return f'<p class="a">{x}</p>'
def SC(x): return f'<div class="sc">{x}</div>'
def D(n,x,p=''): return f'<div class="d"><span class="n">{n}</span>'+(f'<span class="p">({p})</span>' if p else '')+f'{x}</div>'
def block(lines):
    out=[]
    for l in lines:
        if l.startswith('= '): out.append(SC(l[2:]))
        elif l.startswith('@'):
            n,x=l[1:].split(': ',1); p=''
            m=re.match(r'\(([^)]*)\) (.*)',x)
            if m: p,x=m.group(1),m.group(2)
            out.append(D(n,x,p))
        else: out.append(A(x if False else l))
    return '\n'.join(out)
def dl(n,x): return f'<span class="n">{n}</span>{x}</div>'
def _find(n,old):
    pat=re.compile(r'<div class="d"><span class="n">'+re.escape(n)+r'</span>(<span class="p">[^<]*</span>)?'+re.escape(old)+r'</div>')
    m=list(pat.finditer(s)); assert len(m)==1,(len(m),n,old[:60]); return m[0]
def swap(n,old,new):
    global s
    m=_find(n,old); g=m.group(1) or ''
    s=s[:m.start()]+f'<div class="d"><span class="n">{n}</span>{g}{new}</div>'+s[m.end():]
def repl_div(n,old,lines):
    global s
    m=_find(n,old); s=s[:m.start()]+block(lines)+s[m.end():]

# Prologue: Peter
repl_div('Peter','Regarde-moi. Ça va aller. Regarde-moi.',["@Peter: Hé. Hé. Tu aimes les araignées ?","Elle secoue la tête, terrifiée.","@Peter: Moi non plus. On va s'entendre."])
# Act I castle plant
r(A("Une main gantée de métal effleure un écran. Sur l'écran, un petit vaisseau quitte une Terre condamnée."),
  block(["Une main gantée de métal effleure un écran. Sur l'écran, un petit vaisseau quitte une Terre condamnée.","À côté du vaisseau, un chiffre : 5. Cinq signatures à bord.","Il y a huit passagers dans ce vaisseau. La machine ne le sait pas."]))
# Victor / Reed
swap('Victor','Voilà une entrée en matière inhabituelle.',"Vingt ans que tu n'as pas prononcé cette phrase. Répète-la. Lentement.")
swap('Reed','Il existe forcément une solution.',"Il y a une solution. Je ne l'ai pas encore trouvée, c'est tout.")
swap('Victor',"Et si tu n'avais pas le choix ?","Et si la solution, c'était de choisir laquelle des deux meurt ?")
swap('Victor',"C'est exactement pour ça que tu échoueras.","Tu chercheras encore quand il n'y aura plus rien à sauver. Tu es le seul homme que je connaisse capable de mourir en vérifiant ses calculs.")
swap('Reed','Alors aide-nous.','Alors aide-moi. Une fois. Comme à l\'université.')
swap('Victor',"Je vous aide déjà. Tu ne le sais pas encore.","À l'université, c'est moi qui ne t'ai pas écouté. (un temps) Je t'aide déjà. Tu ne le sais pas encore.")
# Odin
swap('Odin',"Non. Aucun de nous ne le peut.","J'ai essayé, une fois. J'ai enfermé ta sœur pour ça. Ne fais pas comme moi.")
# Act II roof Steve/Thor
repl_div('Steve','Alors reviens. On aura besoin de toi.',[
"@Steve: Alors pose-lui une question pour moi.",
"@Thor: Laquelle ?",
"@Steve: Il m'a donné onze ans où personne ne m'a trouvé. Ni la TVA, ni personne. Demande-lui si on peut les donner à quelqu'un d'autre.",
"@Thor: (un temps) Tu veux rendre un cadeau de Loki. Personne n'a jamais essayé. En général, on court.",
"@Steve: Et reviens."])
# Loki citadel 1
swap('Loki','Tu as changé, Thor.','Tu as frappé avant d\'entrer. Tu es malade ?')
swap('Thor',"J'ai eu de bons professeurs.","J'ai appris les bonnes manières. Il fallait bien que l'un de nous deux s'y mette.")
# Loki citadel 2 + Steve's question
swap('Loki',"Tu as enfin appris quelque chose, grand frère.","Tu viens de faire la chose la plus stupide de ta vie. Et tu as eu une très longue vie.")
repl_div('Thor',"J'ai eu un bon professeur.",[
"@Thor: Tu m'as manqué aussi.",
"Un temps. Thor se souvient de quelque chose.",
"@Thor: Le capitaine. Celui que tu as caché. Il demande si ce que tu lui as donné peut servir à quelqu'un d'autre.",
"Loki le regarde longtemps. Pour la première fois, il a l'air surpris.",
"@Loki: Personne ne m'a jamais rendu un cadeau.",
"@Loki: Dis-lui que le fil ne se coupe pas. Il se donne. Une fois. À une seule chose. Ce qu'il touchera laissera sa trace dans le monde qui meurt, et partira sans elle.",
"@Thor: Invisible.",
"@Loki: Ce qui part, oui. Pas la porte par laquelle on part. Une porte, ça se voit toujours. (un temps) Et dis-lui le reste. Quand il l'aura donné, tout le monde le verra. Lui. Sa femme. Son fils. Tout le monde.",
"@Thor: Il le fera quand même.",
"@Loki: Je sais. C'est pour ça que je l'ai caché."])
# Doom / Thor roots
swap('Thor','Ne parle pas de ma famille.',"Mon frère n'est pas un sujet de conversation.")
swap('Doom',"Alors protège-la. Ton frère porte le multivers sur ses épaules. Combien de temps crois-tu qu'il tiendra ?","Alors parlons d'arithmétique. Ton frère porte le multivers sur ses épaules. Combien de temps crois-tu qu'il tiendra ?")
swap('Thor','Je trouverai un moyen.',"Tout le monde m'a dit qu'il était mort. Trois fois. Je l'ai retrouvé trois fois.")
swap('Doom',"Tu cherches toujours un moyen de sauver ceux que tu aimes. C'est admirable. Mais parfois, sauver exige une décision que les autres n'osent pas prendre.","Tu cours après ceux que tu aimes comme un chien après une charrette. Un jour, la charrette tombe dans le ravin. Et le chien avec.")
swap('Thor',"C'est ce que tu te racontes pour justifier les tiennes ?","Tu parles comme quelqu'un qui n'a jamais couru après personne.")
swap('Doom',"Tout pouvoir a un prix. La différence, c'est que certains savent ce qu'ils achètent.","Tout se paie. Moi, je lis la facture avant de signer.")
swap('Thor',"Et d'autres oublient ce qu'ils étaient censés protéger.","Moi, je ne lis pas. Je paie. Et après, je vais frapper celui qui a envoyé la facture.")
swap('Doom','Nous verrons lequel de nous deux avait raison.',"Alors tu vas aimer ce que j'ai apporté.")
# Wakanda: Shuri and her brother
repl_div('Shuri',"Ma mère disait que le Wakanda avait survécu à tout parce qu'il savait se cacher.",[
"@Shuri: Mon frère aurait trouvé. Il trouvait toujours avant moi. Et il me laissait croire que c'était moi.",
"@Reed: Tu y crois encore ?",
"@Shuri: Tous les jours. C'est pour ça que je travaille.",
"@Shuri: Ma mère disait que le Wakanda avait survécu à tout parce qu'il savait se cacher."])
open('scenario.html','w').write(s+tail)
print('scenario ok')
