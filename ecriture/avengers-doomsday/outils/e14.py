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
# Loki tutoie Steve partout
("a repéré votre saut dans le temps. Elle surveille les anomalies. Vous en êtes une.","a repéré ton saut dans le temps. Elle surveille les anomalies. Tu en es une."),
# Loki est le cadet
("poursuit LOKI, huit ans aussi, à travers les haies.","poursuit LOKI, son petit frère, à travers les haies."),
# Owen : même mot de sa mère qu'à l'acte II
("Ma mère disait que c'était un don. (un temps) C'est pas un don. C'est que je sais pas lâcher.","Ma mère disait que j'étais têtu. (un temps) C'est pas ça. C'est que je sais pas lâcher."),
# Charles : Cérébro, pas le fauteuil
("j'aurais pu l'utiliser contre la Terre de Peter Parker.","j'aurais pu me servir de Cérébro contre la Terre de Peter Parker."),
# Sam commande depuis le Conseil, il y a plus d'un mois
("Sam: Trois semaines. Officiellement.","Sam: Un mois. Officiellement."),
("@Sam: Trois semaines. Officiellement.","@Sam: Un mois. Officiellement."),
# Thor n'a plus d'œil sous le bandeau
("son œil sous le bandeau brille à travers le tissu.","l'orbite vide sous le bandeau brille à travers le tissu."),
# Douze places en tout, America comprise
("on devine douze sièges en cercle, autour d'un treizième espace vide : la place d'America.","on devine onze sièges en cercle, autour d'un cercle tracé au sol : la place d'America. Douze places en tout."),
("Il compte les sièges. Douze.","Il compte les places. Douze."),
("Il regarde le Radeau. Douze sièges.","Il regarde le Radeau. Douze places."),
# La liste date du Conseil (Scott en parle à l'acte III, Walker dit « un mois »)
("Il y a deux semaines, Reed m'a demandé de faire une liste.","Le soir du Conseil, Reed m'a demandé de faire une liste."),
# Comment Doom sait qu'ils étaient huit
("Mes instruments ont compté cinq passagers. Vous étiez huit. Qui étaient les trois autres ?","Mes instruments ont compté cinq passagers. Ton vaisseau pesait le poids de huit. Qui étaient les trois autres ?"),
("Ses instruments ont compté cinq passagers. On était huit.","Ses instruments ont compté cinq passagers. Mais il a pesé le vaisseau. On était huit."),
# Pas de date précise pour Brand New Day
("Va-t'en, Thor. Cette année, à New York, j'ai failli","Va-t'en, Thor. À New York, j'ai failli"),
# La porte de la coque est fermée : c'est Sam, à bord, qui parle, et Shuri rouvre
("Sue: (depuis la porte du hangar) Bob… C'est ta place.","Sam: Bob… C'est ta place."),
("Ils sortent de la coque. Dans le hangar,","Shuri rouvre la porte. Ils sortent de la coque. Elle la referme derrière eux. Dans le hangar,"),
# Le Radeau n'a pas de hublot
("Les sangles tremblent. Par le hublot : pas de noir, pas de blanc.","Les sangles tremblent. Sur les écrans de Shuri : pas de noir, pas de blanc."),
# Le cercle d'Owen garde ses couleurs
("Un petit cercle de vert, de gris, de béton normal,","Un petit cercle de couleurs, de béton ordinaire,"),
]
for a,b in E:
    try: rep(a,b)
    except AssertionError as e:
        if a.startswith('@') or a.startswith('Sam: Trois'): continue
        raise
for f in files: open(f,'w').write(txt[f])
print('ok')
