import html, os
exec(open('plan_data.py').read())
e=html.escape
def mm(x):
    m=int(x); s=int(round((x-m)*60)); return f"{m} min" if s==0 else (f"{m} min {s:02d}" if m else f"{s} s")
assert sum(sum(r[9] for r in rows) for _,_,rows in P)==165
v1=open('plan_v1.html').read()
css=v1[:v1.index('<body>')+6]
head_sections=v1[v1.index('<h2>1. Le minutage'):v1.index("<h2 class='act'>PROLOGUE")]
tail=v1[v1.index("<h2 class='act'>3. La confrontation"):v1.index('<h2>5. Propositions')]
out=[css,"<h1>Avengers : Doomsday — ma version</h1><p class='sub'>Étape 3 — Plan détaillé de 165 minutes · version 2 : les Beyonders et les liens avec les 16 titres conseillés par Marvel</p>",head_sections]
heads="<thead><tr><th>N°</th><th style='width:13%'>Scène · lieu, moment</th><th style='width:10%'>Personnages</th><th style='width:12%'>Objectif</th><th style='width:13%'>Conflit</th><th style='width:16%'>Évolution</th><th style='width:14%'>Information révélée</th><th>Durée</th><th style='width:9%'>Transition</th></tr></thead>"
for name,target,rows in P:
    if name=="GÉNÉRIQUE": out.append("<h2>Générique — 8 min</h2>"); continue
    out.append(f"<h2 class='act'>{e(name)} — {target} min</h2><table>{heads}")
    for n,t,l,st,pe,ob,co,ev,rv,d,tr in rows:
        tag=f"<span class='tag {st}'>{st}</span>" if st!='—' else ""
        out.append(f"<tr><td class='n'>{n}</td><td><span class='t'>{e(t)}</span><span class='l'>{e(l)}</span>{tag}</td><td>{e(pe)}</td><td>{e(ob)}</td><td>{e(co)}</td><td>{e(ev)}</td><td>{e(rv)}</td><td class='d'>{mm(d)}</td><td>{e(tr)}</td></tr>")
    out.append("</table>")
out.append(tail.replace("Thunderbolts, Namor, Gambit","Thunderbolts, Namor, Shang-Chi, Gambit").replace("Chacun gagne quelques secondes.","Chacun gagne quelques secondes. Le Néant de Bob tient un passage."))
out.append("""
<h2>5. Les Beyonders, dans ma version</h2>
<table><tr><th style='width:18%'>Règle</th><th>Contenu</th></tr>
<tr><td><b>Ce qu'ils sont</b></td><td>Des êtres d'au-delà du Multivers. Ils ne parlent pas, n'ont pas de visage, ne se battent pas. On ne voit d'eux que des silhouettes géométriques plus grandes que des étoiles, et la couleur qui quitte le monde.</td></tr>
<tr><td><b>Ce qu'ils font</b></td><td>Ils effacent les univers un par un. Chaque effacement secoue les univers voisins : <b>les incursions sont ces secousses</b>, pas la cause.</td></tr>
<tr><td><b>Pourquoi</b></td><td>Jamais expliqué. Johnny ne lit qu'un « inventaire ». « Ils ne nous détestent pas. Ils rangent. » Ce qui fait peur, c'est l'indifférence.</td></tr>
<tr><td><b>Ce qu'on ne peut pas faire</b></td><td>Aucun héros ne peut les toucher. Personne ne les combat à l'écran. Ils ne sont pas des méchants : ils sont la fin.</td></tr>
<tr><td><b>Leur faille</b></td><td>Owen Reece. Il a survécu à l'effacement de son univers : c'est le point immobile. Doom s'en sert pour entrer là où ils ne peuvent rien effacer, et prendre leur pouvoir au moment de la dernière Terre.</td></tr>
<tr><td><b>Lien avec Loki</b></td><td>Loki tient les branches de l'arbre (saison 2). Il est le premier à sentir qu'on l'abat : « La TVA élaguait des branches. Quelque chose est en train d'abattre l'arbre. »</td></tr>
</table>
<p><b>La montée, indice par indice</b> (on ne prononce leur nom qu'en 4.15) :</p>
<table><tr><th>Scène</th><th>Indice</th></tr>
<tr><td>1.4</td><td>Victor : « Ce ne sont pas des accidents. »</td></tr>
<tr><td>1.14</td><td>Les racines s'éteignent sur l'écran de Doom, plus vite que les calculs de Reed.</td></tr>
<tr><td>2.8</td><td>Loki : quelque chose abat l'arbre.</td></tr>
<tr><td>2.9</td><td>Doom : « Ton frère t'a-t-il dit qui tient la hache ? »</td></tr>
<tr><td>2.10</td><td>Owen : « Ils ont tout regardé. Puis il n'y a plus eu de couleurs. »</td></tr>
<tr><td>2.14</td><td>Les Dix Anneaux s'éteignent une seconde à chaque univers qui meurt.</td></tr>
<tr><td>3.5</td><td>Les incursions ressemblent à un signal ; Johnny part le lire.</td></tr>
<tr><td>4.15</td><td>Johnny revient : les Beyonders.</td></tr>
<tr><td>4.24 · PG</td><td>On les voit, une seule fois ; puis ce qu'il en reste, immobile, à Battleworld.</td></tr>
</table>

<h2>6. Les liens avec les 16 titres conseillés par Marvel</h2>
<p>La liste officielle de Disney+ compte 16 titres. Chaque lien est un clin d'œil ou une conséquence, jamais un résumé : le film reste compréhensible sans les avoir vus.</p>
<table><tr><th style='width:22%'>Titre</th><th style='width:10%'>Scènes</th><th>Le lien</th></tr>
<tr><td>X-Men (2000)</td><td>P3, P12</td><td>Charles, Magneto, Mystique, Cérébro : la Terre du prologue est celle de ces films.</td></tr>
<tr><td>X2</td><td>P3, P11, 3.7</td><td>Diablo et son chapelet. Cérébro peut tuer tout un peuple : Charles le sait.</td></tr>
<tr><td>Captain America : First Avenger</td><td>3.4, 4.25, 4.26</td><td>« Fais rien de stupide », inversé par Bucky. La danse promise. Le carton 1943.</td></tr>
<tr><td>Avengers (2012)</td><td>2.3</td><td>La Tour où tout a commencé, devenue la Watchtower : « C'était la Tour Stark. »</td></tr>
<tr><td>Avengers : Infinity War</td><td>2.11</td><td>L'œil que Rocket a donné à Thor : c'est celui qu'il sacrifie.</td></tr>
<tr><td>Avengers : Endgame</td><td>2.2, 2.3, 2.4</td><td>Steve a déjà soulevé Mjolnir ; le vieil homme sur le banc ; le bouclier donné à Sam.</td></tr>
<tr><td>Loki (saisons 1 et 2)</td><td>1.9, 2.8, 2.12, 4.11</td><td>La TVA, les branches, le trône. Les Beyonders abattent l'arbre que Loki tient.</td></tr>
<tr><td>Shang-Chi</td><td>2.14, 4.6, 4.21</td><td>Les Dix Anneaux réagissent à la mort des univers. Shang-Chi combat Doom.</td></tr>
<tr><td>Spider-Man : No Way Home</td><td>P5, P7</td><td>Octavius revenu guéri, allié de Peter. Les Gobelins : le sérum d'Osborn, reproduit.</td></tr>
<tr><td>Black Panther : Wakanda Forever</td><td>3.1, 4.9</td><td>Namor et Talokan. Le vibranium de la coque. Shuri.</td></tr>
<tr><td>Captain America : Brave New World</td><td>2.3, 2.4, 3.1</td><td>Sam, Captain America ; Joaquin, le Faucon. L'adamantium de l'île Céleste pour la coque du Radeau.</td></tr>
<tr><td>Deadpool &amp; Wolverine</td><td>P5, 1.9</td><td>« On a déjà sauvé ce monde une fois. » L'ancrage fantôme reprend l'idée de l'être d'ancrage.</td></tr>
<tr><td>Doctor Strange in the Multiverse of Madness</td><td>2.14</td><td>Le mot « incursion » ; Strange parti en réparer une ; America formée à Kamar-Taj.</td></tr>
<tr><td>Thunderbolts*</td><td>2.1, 2.3, 2.5, 4.21</td><td>Ils voient le vaisseau arriver. Le nom New Avengers. Le Néant de Bob, qui connaît le vide.</td></tr>
<tr><td>Les Quatre Fantastiques : Premiers pas</td><td>3.3, 3.5</td><td>Galactus a voulu Franklin. Johnny a déchiffré son langage : il peut lire celui des Beyonders.</td></tr>
<tr><td>VisionQuest</td><td>—</td><td>Aucun lien : je ne connais pas le contenu de la série, je n'invente rien.</td></tr>
</table>
<p>Je n'utilise pas non plus les quatre minutes ajoutées à la version Encore d'Endgame : elles concernent directement le vrai film, ce qui irait contre ta règle de ne pas exploiter son contenu.</p>
<p><b>Ce qui reste inchangé</b> : les 78 scènes, les durées (165 minutes) et la bible. Shang-Chi, annoncé au casting officiel, est ajouté légèrement (2.14, 4.6, 4.21), sans place dans le Radeau. Wong n'est qu'évoqué.</p>
</body></html>""")
open('plan.html','w').write("\n".join(out))
