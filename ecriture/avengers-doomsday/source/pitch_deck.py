import os
CSS=open('logo.css').read()+'''@page{size:1280px 720px;margin:0}*{box-sizing:border-box}
body{margin:0;background:#0d0d10;color:#ece8de;font-family:'Liberation Sans',Arial,sans-serif}
.s{width:1280px;height:720px;position:relative;overflow:hidden;page-break-after:always;padding:60px 88px 70px;background:#0d0d10;display:flex;flex-direction:column;justify-content:center}
.s:last-child{page-break-after:auto}
.serif,h1,h2,h3,.q{font-family:Georgia,'Liberation Serif',serif}
.k{font-size:15px;letter-spacing:4px;text-transform:uppercase;color:var(--a,#c9a24a);margin-bottom:18px}
h1{font-size:64px;margin:0;line-height:1.05;letter-spacing:1px}
h2{font-size:44px;margin:0 0 26px;line-height:1.12;font-weight:normal}
h3{font-size:25px;margin:0 0 8px;color:var(--a,#c9a24a);font-weight:normal}
p,li{font-size:21px;line-height:1.5;margin:0 0 12px;color:#d6d1c4}
.q{font-size:38px;line-height:1.35;font-style:italic}
.who{font-size:17px;color:#9c968a;margin-top:14px;letter-spacing:1px}
.bar{position:absolute;z-index:1;left:0;top:0;bottom:0;width:10px;background:var(--a,#c9a24a)}
.num{position:absolute;right:40px;bottom:28px;font-size:13px;color:#6d685f;letter-spacing:2px}
.grid{display:grid;gap:22px}.g2{grid-template-columns:1fr 1fr}.g3{grid-template-columns:1fr 1fr 1fr}.g4{grid-template-columns:1fr 1fr 1fr 1fr}
.card{border:1px solid #2f2d29;background:#141418;padding:20px 22px;border-top:3px solid var(--a,#c9a24a)}
.card p{font-size:19.5px;line-height:1.45;margin:0}
.card .q2{font-family:Georgia,serif;font-style:italic;color:#ece8de;font-size:19.5px;margin-top:12px}
.dd{--a:#4fb37e}.sw{--a:#f07a2a}
.act{display:grid;grid-template-columns:180px 1fr;gap:6px 22px;align-items:baseline}
.act b{font-family:Georgia,serif;font-weight:normal;color:var(--a);font-size:23px}
.act span{font-size:21px;line-height:1.42;color:#d6d1c4;margin-bottom:8px}
.tag{display:inline-block;border:1px solid var(--a,#c9a24a);color:var(--a,#c9a24a);padding:4px 12px;font-size:14px;letter-spacing:2px;text-transform:uppercase;margin-right:8px}
.big{font-size:92px;font-family:Georgia,serif;line-height:1}
.dim{color:#8b867b}
table{border-collapse:collapse;width:100%}td{padding:11px 12px;border-bottom:1px solid #2a2824;font-size:19.5px;line-height:1.4;vertical-align:top;color:#d6d1c4}
td.n{font-family:Georgia,serif;font-size:22px;color:#ece8de;width:150px}
th{text-align:left;font-weight:normal;font-size:14px;letter-spacing:2px;text-transform:uppercase;padding:6px 12px;border-bottom:1px solid #4a463e}
th.dd{color:#4fb37e}th.sw{color:#f07a2a}
.foot{position:absolute;left:88px;bottom:28px;font-size:12px;color:#5f5a52}
'''
S=[]
def slide(cls,html): S.append((cls,html))
# 1
slide('','''<div style="position:absolute;inset:0;background:linear-gradient(90deg,#0d2219 0%,#0d0d10 48%,#0d0d10 52%,#2a0f0e 100%)"></div>
<div style="position:relative;height:100%;display:flex;flex-direction:column;justify-content:center">
<div class="k">Deux longs métrages · Adaptation originale</div>
<div style="display:flex;gap:90px;align-items:center;margin-top:10px"><div class="logo dd" style="--s:118px"><div class="av">AVENGERS</div><div class="sw2"><div class="sub">DOOMSDAY</div><div class="rule"></div></div></div><div class="logo sw" style="--s:118px"><div class="av">AVENGERS</div><div class="sw2"><div class="sub">SECRET WARS</div><div class="rule"></div></div></div></div>
<p style="margin-top:34px;font-size:24px" class="serif">La fin du monde. Et ce qu'on en rend.</p>
<p class="dim" style="margin-top:40px;font-size:17px">Scénarios originaux écrits par : ______________________________</p></div>''')
# 2
slide('','''<div class="bar"></div><div class="k">Le projet</div>
<h2>Deux films écrits en entier, pensés comme un seul récit.</h2>
<div class="grid g3" style="margin-top:20px">
<div class="card"><h3>Deux scénarios complets</h3><p>163 pages chacun, en cinq actes, avec scène post-générique. Environ 2 h 50 par film.</p></div>
<div class="card"><h3>Une adaptation libre</h3><p>Inspirée de <i>Secret Wars</i> (Jim Shooter, 1984 ; Jonathan Hickman, 2015), <i>VisionQuest</i>, <i>Brand New Day</i>, <i>Young Avengers</i>.</p></div>
<div class="card"><h3>Un dossier de production</h3><p>Dossiers de présentation, plan scène par scène, séquencier, et une roadmap qui garde chaque décision d'écriture.</p></div>
</div>
<p style="margin-top:34px;font-size:20px" class="dim">Pas d'Iron Man à l'écran : Tony Stark n'existe plus que dans une armure qui se souvient de son visage.</p>''')
# 3
slide('','''<div style="display:flex;height:100%;align-items:center;gap:60px">
<div style="flex:1" class="dd"><div class="k">Première réplique de Doomsday</div><div class="big" style="color:#a9d6bd">Tout meurt.</div><p class="who">REED RICHARDS</p></div>
<div style="width:1px;height:300px;background:#3a3732"></div>
<div style="flex:1" class="sw"><div class="k">Dernière réplique de Secret Wars</div><div class="big" style="color:#ffb070">Tout vit.</div><p class="who">VICTOR VON DOOM</p></div></div>''')
# 4 Doomsday logline
slide('dd','''<div class="bar"></div><div class="k">Film 1 · Avengers : Doomsday</div>
<h2 style="font-size:40px">Caché depuis onze ans avec Peggy et leur fils dans un univers qui n'est pas le sien, Steve Rogers est retrouvé au moment où les Terres du multivers commencent à se détruire entre elles.</h2>
<p style="font-size:24px">Pendant que les héros construisent un radeau de douze places pour survivre à la fin de tout, Victor von Doom attend que le dernier monde s'éteigne pour en prendre le pouvoir.</p>
<div style="margin-top:34px"><span class="tag">Super-héros</span><span class="tag">Drame choral</span><span class="tag">Fin du monde</span><span class="tag">2 h 50</span></div>''')
# 5 question
slide('dd','''<div class="bar"></div><div class="k">La question de Doomsday</div>
<h2>Quand on ne peut pas sauver tout le monde, qui a le droit de choisir ?</h2>
<div class="q" style="margin-top:40px">« Chez moi, celui qui choisit se met en dernier. Toi, tu t'es mis en premier. »</div>
<p style="margin-top:34px">Les héros font une liste et paient le prix de chaque nom. Doom, lui, se met en haut de la sienne. Et il gagne, parce qu'il est le seul à ne rien sacrifier de lui-même.</p>''')
# 6 moments
slide('dd','''<div class="bar"></div><div class="k">Doomsday · Quatre moments</div>
<div class="grid g4" style="margin-top:10px">
<div class="card"><h3>Le prologue</h3><p>Dix minutes pour s'attacher à Peter Parker, celui que les héros sont venus tuer. Il meurt en retenant un immeuble au-dessus d'une petite fille.</p><p class="q2">« Tu aimes les araignées ? Moi non plus. On va s'entendre. »</p></div>
<div class="card"><h3>Le marteau noir</h3><p>Doom a tout fait pour que Thor se croie indigne. Le marteau des indignes refuse de bouger. Thor éclate de rire.</p><p class="q2">« Il ne veut pas de moi ! Tu entends, Victor ? »</p></div>
<div class="card"><h3>Le visage</h3><p>L'éclair fend le masque de Doom. Dessous : le visage de Tony Stark, refait par les nanites de son armure.</p><p class="q2">« Je voulais sa force. Pas sa fin. »</p></div>
<div class="card"><h3>La cuisine</h3><p>Le monde devient blanc. Pas de discours. Steve et Peggy dansent mal sur un vieux disque.</p><p class="q2">« Tu es toujours en retard. Mais tu arrives toujours. »</p></div>
</div>''')
# 7 structure DD
slide('dd','''<div class="bar"></div><div class="k">Doomsday · Structure</div>
<div class="act">
<b>Prologue</b><span>Les X-Men posent une bombe sur la Terre de Peter Parker. Son monde disparaît. « Nous avons gagné. » / « Non. Nous avons survécu. »</span>
<b>Acte I</b><span>Reed découvre les incursions et trouve une famille sans passé : Steve, Peggy et leur fils, cachés par Loki.</span>
<b>Acte II</b><span>Steve retrouve Sam et Bucky. Thor donne un œil et un bras pour la Force d'Odin. Doom recrute Owen Reece et Banner.</span>
<b>Acte III</b><span>Trois plans : un radeau de douze places, une veille, une bombe. Steve refuse la bombe.</span>
<b>Acte IV</b><span>Deux équipes s'affrontent, puis évacuent ensemble. Magneto détruit son propre monde.</span>
<b>Acte V</b><span>Les Beyonders effacent le dernier univers. Thor et Bob donnent leur place. Doom prend le pouvoir. Steve rentre danser.</span>
<b>Post-générique</b><span>Un monde recousu. Le Radeau tombe dans une cité de tombeaux. T'Challa en sort : « Ici, il ne regarde jamais. »</span>
</div>''')
# 8 SW logline
slide('sw','''<div class="bar"></div><div class="k">Film 2 · Avengers : Secret Wars</div>
<h2 style="font-size:40px">Le multivers est mort. Sur ses ruines, Victor von Doom a recousu un monde dont il est le dieu, et où personne ne se souvient d'avant.</h2>
<p style="font-size:24px">Cachés dans la seule cité où il ne regarde jamais, celle des morts, dix rescapés et un roi arrivé trop tard préparent la guerre qui doit tout rendre : les souvenirs, les noms, et même un visage.</p>
<div style="margin-top:34px"><span class="tag">Super-héros</span><span class="tag">Film de guerre</span><span class="tag">Fantastique</span><span class="tag">2 h 50</span></div>''')
# 9 question
slide('sw','''<div class="bar"></div><div class="k">La question de Secret Wars</div>
<h2>Que fait-on du pouvoir, une fois qu'on l'a pris ?</h2>
<div class="q" style="margin-top:30px">« Avec ce pouvoir… Tu aurais fait mieux ? »</div>
<div class="q" style="margin-top:14px;color:#ffb070">« Je t'aurais demandé de l'aide. »</div>
<p style="margin-top:34px">Doom a tout pris pour ne plus dépendre de personne. Des gens qui n'ont presque rien le battent en faisant l'inverse : en demandant de l'aide, et en se la donnant.</p>''')
# 10 moments SW
slide('sw','''<div class="bar"></div><div class="k">Secret Wars · Quatre moments</div>
<div class="grid g4" style="margin-top:10px">
<div class="card"><h3>Le diner</h3><p>Scott parle à une serveuse qui ne le reconnaît pas : sa fille, à qui Doom a donné une autre vie. Il lui raconte l'histoire du rat.</p><p class="q2">« On n'était pas morts, papa. On était en retard. »</p></div>
<div class="card"><h3>L'ombre de Bob</h3><p>Doom propose à Bob de lui retirer le Néant, sa part noire. Bob refuse, fend le masque, et meurt.</p><p class="q2">« Elle est à moi, l'ombre. »</p></div>
<div class="card"><h3>« Yibambe ! »</h3><p>T'Challa affronte Doom avec tous les morts du Wakanda derrière lui. Sa lance cloue la main de Doom, ouverte.</p><p class="q2">« La mort n'est pas une fin. C'est un point de départ. »</p></div>
<div class="card"><h3>Le visage rendu</h3><p>Reed refait le multivers. Le souvenir d'une mère rend à Victor son propre visage. Il marche, inconnu, dans un monde neuf.</p><p class="q2">« Tout vit. »</p></div>
</div>''')
# 11 structure SW
slide('sw','''<div class="bar"></div><div class="k">Secret Wars · Structure</div>
<div class="act">
<b>Acte I</b><span><i>La cité des morts.</i> Battleworld naît en une nuit. Les rescapés se cachent chez les morts, où T'Challa les attend. Reed va mentir à Doom.</span>
<b>Acte II</b><span><i>Le palais.</i> Wanda couvre le mensonge de Reed. T'Challa raconte d'où il vient. Bob est retrouvé. Doom tue Strange.</span>
<b>Acte III</b><span><i>Les morts parlent.</i> La mère de Victor cherche son fils. Cassie et les Young Avengers se réveillent. Le plan est arrêté.</span>
<b>Acte IV</b><span><i>La guerre secrète.</i> Sentry contre Doom, l'assaut du palais, Wanda libérée, Johnny et Banner. Sam soulève Mjolnir.</span>
<b>Acte V</b><span><i>Ce qu'on rend.</i> Owen ouvre la main. T'Challa meurt en finissant son plan. Reed refait le monde et rend à Victor son visage.</span>
<b>Post-générique</b><span>Krakoa sort de l'eau, et Mister Sinister attend les mutants. LES X-MEN REVIENDRONT.</span>
</div>''')
# 12 personnages
slide('','''<div class="bar"></div><div class="k">Les arcs sur deux films</div>
<table><tr><th></th><th class="dd">Doomsday</th><th class="sw">Secret Wars</th></tr>
<tr><td class="n">Reed</td><td>Perd sa famille. Ment mal.</td><td>Ment enfin bien, pour protéger les autres. Refait le multivers sans recréer son fils.</td></tr>
<tr><td class="n">Doom</td><td>Gagne, parce qu'il ne sacrifie rien de lui.</td><td>Perd tout, retrouve son visage, et vit.</td></tr>
<tr><td class="n">Sam</td><td>Fait la liste et se met en dernier.</td><td>Soulève Mjolnir. Dit les noms sur la colline.</td></tr>
<tr><td class="n">T'Challa</td><td>Descend d'un vaisseau, à la dernière image.</td><td>Répare vingt ans de silence, et meurt en roi des morts.</td></tr>
<tr><td class="n">Bob</td><td>Prend une place, puis la donne et tombe.</td><td>Fait la paix avec son ombre et meurt entier.</td></tr>
<tr><td class="n">Young Avengers</td><td>Disparaissent dans le blanc, sur le fil de Billy.</td><td>Se réveillent et libèrent Wanda.</td></tr>
<tr><td class="n">Steve et Thor</td><td>Meurent en donnant ce qu'ils ont.</td><td>Restent dans un marteau et une branche.</td></tr>
</table>''')
# 13 fils
slide('','''<div class="bar"></div><div class="k">Ce qui relie les deux films</div>
<div class="grid g3">
<div class="card"><h3>Le Radeau</h3><p>Douze places, dix rescapés. Doom ne le découvre jamais : Strange, Wanda, Reed et Bob le protègent, chacun à leur prix.</p></div>
<div class="card"><h3>Mjolnir</h3><p>Steve le laisse debout sur un toit. Doom bâtit son trône autour sans pouvoir le soulever. Sam, si.</p></div>
<div class="card"><h3>L'arbre de Thor</h3><p>Une branche plantée dans la cité des morts. Elle grandit, elle attire les dieux, et Loki revient par elle.</p></div>
<div class="card"><h3>Le visage de Doom</h3><p>Celui de Tony, porté par une armure qui ne lâche pas. Rendu à la fin par le souvenir d'une mère.</p></div>
<div class="card"><h3>La liste de Sam</h3><p>D'abord une liste de survivants. Puis une liste de noms qu'on dit à voix haute, à dix.</p></div>
<div class="card"><h3>Le mensonge</h3><p>« Tu as toujours très mal menti, Reed. » devient « Tu as appris à mentir. » / « J'ai appris à me taire. »</p></div>
</div>''')
# 14 intentions
slide('','''<div class="bar"></div><div class="k">Intentions</div>
<h2>Une fin du monde à hauteur d'homme.</h2>
<div class="grid g2" style="margin-top:6px">
<div><h3>Des choix, pas des coups</h3><p>Les batailles sont immenses, mais chaque victoire se joue sur un geste : une place qu'on laisse, un nom qu'on dit, une main qu'on ouvre.</p>
<h3 style="margin-top:22px">Des voix distinctes</h3><p>Steve parle peu, Doom affirme, Ben plaisante pour ne pas pleurer, les Young Avengers parlent trop vite.</p></div>
<div><h3>Des morts qui comptent</h3><p>Peter, Thor, Bob, Johnny, Strange, T'Challa : chaque mort est préparée, et chacune donne quelque chose aux vivants.</p>
<h3 style="margin-top:22px">Un méchant qui a ses raisons</h3><p>Doom n'est pas un monstre : un homme qui a perdu sa mère à sept ans et qui ne fait plus confiance au hasard.</p></div>
</div>''')
# 15 prêt
slide('','''<div class="bar"></div><div class="k">Ce qui est prêt</div>
<div class="grid g2">
<div class="card dd"><h3>Avengers : Doomsday</h3><p>Scénario complet (163 pages, 2 h 50)<br>Dossier de présentation<br>Dossier complet</p></div>
<div class="card sw"><h3>Avengers : Secret Wars</h3><p>Scénario complet (163 pages, 2 h 50)<br>Dossier de présentation<br>Plan scène par scène (97 scènes) et séquencier<br>Roadmap des décisions d'écriture</p></div>
</div>
<p style="margin-top:36px;font-size:22px" class="serif">Deux films de la même durée, minutés au dixième de minute, où chaque scène a une fonction et chaque fil posé dans le premier film se referme dans le second.</p>''')
# 16 fin
slide('','''<div style="position:absolute;inset:0;background:linear-gradient(90deg,#0d2219 0%,#0d0d10 48%,#0d0d10 52%,#2a0f0e 100%)"></div>
<div style="position:relative;height:100%;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center">
<div class="q" style="font-size:46px">« Tout meurt. »</div><div class="q" style="font-size:46px;color:#ffb070;margin-top:10px">« Tout vit. »</div>
<p style="margin-top:46px;font-size:20px;letter-spacing:4px" class="dim">AVENGERS : DOOMSDAY · AVENGERS : SECRET WARS</p>
<p class="dim" style="margin-top:14px;font-size:16px">Scénarios originaux écrits par : ______________________________</p></div>''')
out=''
for i,(c,h) in enumerate(S,1):
    foot='<div class="foot">Texte de démonstration écrit à titre personnel, sans but commercial. Personnages et univers Marvel : leurs ayants droit.</div>' if i in (1,len(S)) else ''
    out+=f'<section class="s {c}">{h}<div class="num">{i:02d} / {len(S):02d}</div>{foot}</section>\n'
open('pitch_deck.html','w').write(f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Avengers : Doomsday et Secret Wars — pitch deck</title><style>{CSS}</style></head><body>{out}</body></html>')
print(len(S))
