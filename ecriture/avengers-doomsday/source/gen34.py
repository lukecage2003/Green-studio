import html,re
e=html.escape
src=open('scenario.html').read()
css=src[:src.index('</style>')]+""".card{ text-align:center; font-weight:bold; font-size:14pt; margin:10px 0; letter-spacing:2px; }
.fin{ text-align:center; font-weight:bold; margin:30px 0; }
</style></head><body>"""
out=[css,"""<div class="cover"><h1>AVENGERS : DOOMSDAY</h1><p>ma version</p><p style="margin-top:30px">Troisième et quatrième actes, post-générique</p><p style="margin-top:20px; font-size:9.5pt">Étape 4 — réécriture intégrale · version 4 (étape 5 : confrontation finale)</p></div>"""]
for f in ['a3','a4a','a4b','a4c','a4d']:
    for line in open(f'e4/{f}.txt'):
        l=line.rstrip('\n').strip()
        if not l: continue
        if l.startswith('### '): out.append(f'<div class="act">{e(l[4:])}</div>')
        elif l=='= FIN': out.append('<div class="fin">FIN</div>')
        elif l.startswith('= '): out.append(f'<div class="sc">{e(l[2:])}</div>')
        elif l.startswith('>> '): out.append(f'<div class="tr">{e(l[3:])}</div>')
        elif l in ('1943 — DÉBUT','2028 — FIN'): out.append(f'<div class="card">{e(l)}</div>')
        elif l.startswith('@'):
            name,txt=l[1:].split(':',1); txt=txt.strip(); par=''
            m=re.match(r'^\(([^)]*)\)\s*(.*)$',txt)
            if m: par,txt=m.group(1),m.group(2)
            p=f'<span class="p">({e(par)})</span>' if par else ''
            out.append(f'<div class="d"><span class="n">{e(name)}</span>{p}{e(txt)}</div>')
        else: out.append(f'<p class="a">{e(l)}</p>')
out.append("""<div class="note"><b>Étape 5 — La confrontation finale, couche par couche</b>
<p>Principe : Doom a un coup d'avance sur tout ce qu'il connaît. Son seul angle mort, c'est ce que Reed est devenu : un homme qui a accepté de perdre. Doom l'attend en train de sauver tout le monde (« C'est pour cela que tu échoueras encore ») ; Reed ne cherche plus qu'à cacher douze personnes.</p>
<ul>
<li><b>Reed, intellectuelle</b> : il comprend que Doom s'est servi de ses calculs, puis que Doom n'a jamais parlé du Radeau. Sa contre-attaque n'est pas de le battre : c'est d'allumer toute la tour pour noyer la signature du Radeau.</li>
<li><b>Sam, stratégique</b> : il envoie tout le monde au-devant de Doom, fait tourner les attaques par radio, garde Joaquin entre Doom et l'escalier, et choisit le moment du dernier coup de Thor.</li>
<li><b>Thor, limité</b> : la Force d'Odin a été épuisée par le pont de l'évacuation. Son dernier éclair ne fait que fêler le masque de Doom. Banner refuse de le frapper.</li>
<li><b>Le collectif</b> : Namor, Shang-Chi, Yelena, Gambit, Walker, Red Guardian, Ghost, Diablo, Magneto, Bucky, Steve, Joaquin. Chacun achète quelques secondes ; chaque attaque a été prévue.</li>
<li><b>Mystique</b> : déguisée en Reed, elle retient le regard de Doom au moment exact où Ben passe derrière une fenêtre de l'escalier.</li>
<li><b>Shuri et Forge</b> : les runes des sorcières bloquent le portail d'America. Forge transforme leur psalmodie en onde ; Shuri l'inverse avec le vibranium de la coque.</li>
<li><b>America, décisive</b> : elle ouvre le passage au deuxième essai. Bob tient la bulle.</li>
<li><b>Owen, indispensable</b> : Steve lui parle au lieu de le frapper. Owen choisit Doom. Sans lui, Doom n'aurait rien pu faire.</li>
<li><b>L'équipe de Doom</b> : les trois sorcières (les runes), Strange et Clea (démasqués par Shang-Chi), Banner (les gants, dessinés d'après le bras brûlé du claquement de doigts). Strange sent le Radeau partir et se tait.</li>
</ul>
<p>Résultat : les héros ne battent pas Doom. Ils lui cachent douze personnes. Doom ne découvre le Radeau qu'après le générique.</p>
<p><b>Banner</b> : il est planté à l'acte II (« Disparu. Son labo vide. Ses lunettes sur la table. ») et au château (une silhouette derrière une vitre, un bras couvert de cicatrices). Il est révélé sur le toit face à Thor (« Ami du travail ? »).</p>
</div>""")
open('actes34.html','w').write('\n'.join(out))
