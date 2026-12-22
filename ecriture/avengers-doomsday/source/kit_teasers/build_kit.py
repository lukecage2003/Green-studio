# -*- coding: utf-8 -*-
# Construit le kit de production des teasers (HTML -> PDF avec Playwright).
import html, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit_data import STYLE, NEG, CHARS, DD, SW, VOICES
E = html.escape

def logo(kind, s):
    sub = 'DOOMSDAY' if kind == 'dd' else 'SECRET WARS'
    return f'<div class="logo {kind}" style="--s:{s}px"><div class="av">AVENGERS</div><div class="sw2"><div class="sub">{sub}</div><div class="rule"></div></div></div>'

def fmt(t):
    return f"{int(t//60)}:{int(round(t%60)):02d}"

def retime(T):
    t = 0; mv = []
    for name, _, mood, shots in T['movements']:
        t0 = t; ns = []
        for sh in shots:
            ns.append((sh[0], fmt(t)) + tuple(sh[2:])); t += sh[2]
        mv.append((name, f"{fmt(t0)} – {fmt(t)}", mood, ns))
    T['movements'] = mv; T['total'] = t
    T['len'] = f"{fmt(t).replace(':',' min ')} s environ"
    return T

def gen_shots(T):
    return [s for _,_,_,shots in T['movements'] for s in shots if s[5]]

def shot_html(s, film):
    sid, t0, d, cad, act, img, mot, snd, txt = s
    h = f'<div class="shot {film}"><div class="sh"><span class="id">{sid}</span><span>{t0} · {d} s</span><span class="cad">{E(cad)}</span></div>'
    h += f'<p class="act">{E(act)}</p>'
    if img:
        h += f'<div class="pr"><b>IMAGE</b><code>{E(img)}, <i>+ STYLE {film.upper()}</i></code></div>'
        h += f'<div class="pr"><b>ANIMATION</b><code>{E(mot)}</code></div>'
    else:
        h += '<div class="pr none"><b>À GÉNÉRER</b>Rien : je le fais au montage.</div>'
    h += f'<div class="snd"><b>SON</b>{E(snd)}</div>'
    if txt:
        h += f'<div class="snd"><b>À L\'ÉCRAN</b><span class="cap">{E(txt)}</span></div>'
    return h + '</div>'

def teaser(T, film, num):
    n = len(gen_shots(T))
    h = f'<section class="pb"><div class="kick {film}">TEASER {num}</div><h1>{E(T["title"])}</h1>'
    h += f'<p class="lead">Durée : {T["len"]} · {n} plans à générer · format cinéma 2.39:1 (version verticale p. « Montage »).</p>'
    h += f'<p class="note">{E(T["logline"])}</p>'
    h += '<h2>Vue d\'ensemble</h2><table class="ov"><tr><th>Mouvement</th><th>Temps</th><th>Plans</th><th>Ambiance sonore</th></tr>'
    for name, tc, mood, shots in T['movements']:
        h += f'<tr><td><b>{E(name.split(" — ")[-1])}</b></td><td>{tc}</td><td>{", ".join(s[0] for s in shots)}</td><td>{E(mood)}</td></tr>'
    h += '</table>'
    h += '</section>'
    for name, tc, mood, shots in T['movements']:
        h += f'<section class="mv"><div class="keep"><h2 class="mvh {film}">{E(name)} <span>{tc}</span></h2><p class="small">{E(mood)}</p>{shot_html(shots[0], film)}</div>'
        h += ''.join(shot_html(s, film) for s in shots[1:]) + '</section>'
    return h

def build(out):
    retime(DD); retime(SW)
    nd, ns = len(gen_shots(DD)), len(gen_shots(SW))
    nshots = nd + ns
    css = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit.css')).read()
    h = ['<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Kit de production – Teasers animés</title>',
         '<link rel="stylesheet" href="../logo.css"><style>', css, '</style></head><body>']
    # Couverture
    h.append(f'''<section class="cover"><div class="ck">KIT DE PRODUCTION · v2</div>
<div class="cl">{logo("dd",150)}</div><div class="cl">{logo("sw",150)}</div>
<div class="ct">Deux teasers façon blockbuster</div>
<div class="cs">Découpage plan par plan · prompts image et animation · fiches personnages · voix · musique · montage</div>
<div class="cf">Scénario original écrit par : ______________________<br><span>Fan-fiction · document de travail non commercial · personnages Marvel : leurs ayants droit</span></div></section>''')
    # Mode d'emploi
    h.append(f'''<section class="pb"><h1>Comment utiliser ce kit</h1>
<p class="lead">Ce kit te permet de fabriquer les deux teasers avec des outils d'IA. Tu génères les images et les plans ; je fais le montage, les textes, les logos et le mixage.</p>
<h2>Les cinq étapes, dans cet ordre</h2>
<ol class="steps">
<li><b>Les fiches personnages.</b> Génère d'abord une fiche par personnage (page « Fiches personnages »). Garde la meilleure image de chacun : c'est ta référence pour tout le reste.</li>
<li><b>Les images clés.</b> Pour chaque plan, colle le prompt IMAGE, ajoute le bloc STYLE du film, et joins l'image de référence des personnages présents. </li>
<li><b>L'animation.</b> Mets chaque image dans l'outil vidéo (mode « image vers vidéo ») avec le prompt ANIMATION. Les outils font souvent 5 s minimum : ce n'est pas grave, je coupe.</li>
<li><b>Les voix.</b> Crée une voix originale par personnage (page « Voix ») et enregistre les répliques, une par fichier.</li>
<li><b>Le montage.</b> Envoie-moi tout. Je monte selon les minutages du kit.</li>
</ol>
<h2>Les outils</h2>
<table class="ov"><tr><th>Étape</th><th>Outils courants</th><th>Ce qui compte</th></tr>
<tr><td>Images</td><td>Nano Banana, Midjourney, Flux</td><td>Pouvoir joindre une image de référence pour garder le même visage.</td></tr>
<tr><td>Animation</td><td>Kling, Hailuo (MiniMax), Runway, Veo, Seedance</td><td>Le mode « image vers vidéo ».</td></tr>
<tr><td>Voix</td><td>ElevenLabs (Voice Design)</td><td>Créer des voix <b>originales</b> à partir d'une description.</td></tr>
<tr><td>Musique</td><td>Suno, ou un son tendance dans TikTok</td><td>Un morceau instrumental original.</td></tr>
<tr><td>Montage</td><td>Moi, ou CapCut</td><td>Les minutages et cartons de ce kit.</td></tr></table>
<h2>Ce que ça représente</h2>
<ul class="dots">
<li><b>{nshots} plans animés</b> ({nd} pour Doomsday, {ns} pour Secret Wars) et <b>{len(CHARS)} fiches personnages</b>, soit {nshots+len(CHARS)} images.</li>
<li>Compte <b>2 à 3 essais par plan</b> : c'est normal de jeter des prises.</li>
<li>Un mois d'abonnement dans un outil d'images, un outil vidéo et un outil de voix suffit en général : à peu près 10 à 30 € par outil (prix à vérifier sur leurs sites).</li>
<li>Pour comparer : sur vidIQ, un plan de 5 s coûte 30 crédits, donc environ {nshots*30} crédits pour un seul essai de chaque plan.</li>
</ul>
<h2>Ce que tu m'envoies</h2>
<ul class="dots">
<li>Les plans animés, nommés avec leur numéro : <code class="in">D02.mp4</code>, <code class="in">S07.mp4</code>…</li>
<li>Les voix, une réplique par fichier : <code class="in">D02_reed.mp3</code>, <code class="in">S07_tchalla_1.mp3</code>…</li>
<li>La musique si tu en as fait une.</li></ul>
<h2>Les règles</h2>
<ul class="dots">
<li>Pas de logo Marvel, pas de date de sortie, pas de visage d'acteur réel.</li>
<li>Les costumes sont décrits avec nos propres mots : les outils refusent souvent de copier les designs exacts.</li>
<li>Pas de clonage de voix d'acteurs ou de doubleurs : uniquement des voix créées de zéro.</li>
<li>Les prompts sont en anglais parce que les outils le comprennent mieux. Les répliques restent en français.</li></ul></section>''')
    # Bible de style
    h.append(f'''<section class="pb"><h1>La bible de style</h1>
<p class="lead">L'idée : des teasers construits comme celui d'Infinity War. Du cinéma réaliste, des plans larges et sombres, beaucoup de silence, et une montée qui explose à la fin. Les images, les visages et la musique restent les nôtres.</p>
<h2>Le bloc STYLE, à coller à la fin de chaque prompt image</h2>
<div class="pr big dd"><b>STYLE DD</b><code>{E(STYLE["DD"])}</code></div>
<div class="pr big sw"><b>STYLE SW</b><code>{E(STYLE["SW"])}</code></div>
<h2>Le prompt négatif (si l'outil en accepte un)</h2>
<div class="pr big"><b>NÉGATIF</b><code>{E(NEG)}</code></div>
<h2>Les couleurs</h2>
<div class="pal"><div class="sw1"><span style="background:#1d2a24"></span><span style="background:#5c6b66"></span><span style="background:#4fb37e"></span><span style="background:#d9efe2"></span><p><b>Doomsday</b> : acier, vert maladif, blanc dur. Un monde qui s'éteint.</p></div>
<div class="sw1"><span style="background:#1e1030"></span><span style="background:#8e1710"></span><span style="background:#f07a2a"></span><span style="background:#ffc46b"></span><p><b>Secret Wars</b> : orange brûlé, or, violet nuit. Un monde trop beau pour être vrai.</p></div></div>
<h2>Les jetons de personnages</h2>
<p>Dans les prompts, <code class="in">[REED]</code>, <code class="in">[DOOM]</code>, etc. veulent dire : <b>joins l'image de référence du personnage</b> et remplace le jeton par sa description courte en anglais (page suivante). Écris toujours le personnage avec la même description, mot pour mot : c'est ce qui le garde identique d'un plan à l'autre.</p>
<h2>La structure, comme dans Infinity War</h2>
<ol class="steps">
<li><b>L'ouverture dans l'espace.</b> Un plan très lent sur une planète, une voix off calme. Les répliques sont séparées par des noirs.</li>
<li><b>Les scènes calmes.</b> Des moments intimes, des visages, presque pas de musique. On pose les enjeux sans rien expliquer.</li>
<li><b>Le méchant sort de l'ombre.</b> La musique se coupe. Il apparaît lentement dans le noir, et parle doucement.</li>
<li><b>Le thème éclate.</b> La musique héroïque arrive enfin : des plans d'action de plus en plus courts.</li>
<li><b>Tout le monde charge.</b> Un grand plan large au ralenti où les héros courent ensemble vers la caméra.</li>
<li><b>Le titre sort du noir.</b> Une lumière glisse sur le métal du logo.</li>
<li><b>La scène bonus.</b> Après le titre, une dernière réplique : inquiétante pour Doomsday, drôle pour Secret Wars.</li></ol>
<h2>Les règles d'image</h2>
<ul class="dots">
<li><b>Le format cinéma.</b> Génère en 16:9 en gardant l'action dans la bande du milieu : j'ajoute les bandes noires pour le format 2.39:1.</li>
<li><b>Les visages.</b> Toujours des visages originaux. Le bloc STYLE le précise déjà ; si l'outil sort un acteur connu, refais la prise.</li>
<li><b>Les noirs.</b> Laisse beaucoup d'ombre dans l'image : le teaser respire grâce à elle.</li>
<li><b>Les cartons.</b> Texte blanc, sobre, en capitales, sur fond noir.</ul></section>''')
    # Fiches personnages
    h.append('<section class="pb"><h1>Les fiches personnages</h1><p class="lead">À faire en premier. Un prompt par personnage, puis garde ta meilleure image comme référence.</p>')
    h.append(f'<div class="pr big"><b>MODÈLE DE PROMPT</b><code>character reference sheet of <i>[description courte]</i>, front view, three-quarter view and side view, full body and a close-up of the face, plain neutral grey studio background, consistent design, realistic, <i>+ STYLE du film</i>, no text</code></div><div class="chars">')
    for tok, name, films, fr, en in CHARS:
        h.append(f'<div class="ch"><div class="chh"><code class="in">[{tok}]</code> <b>{E(name)}</b><span>{E(films)}</span></div><p>{E(fr)}</p><div class="pr"><b>EN</b><code>{E(en)}</code></div></div>')
    h.append('</div></section>')
    h.append(teaser(DD, 'dd', 1))
    h.append(teaser(SW, 'sw', 2))
    # Voix
    h.append('<section class="pb"><h1>Les voix</h1><p class="lead">Dans ElevenLabs, utilise « Voice Design » : tu décris la voix et l\'outil en crée une nouvelle. Une voix par personnage, réutilisée dans les deux teasers.</p><table class="ov"><tr><th>Personnage</th><th>Description de la voix (à traduire en anglais dans l\'outil si besoin)</th></tr>')
    for n, d in VOICES:
        h.append(f'<tr><td><b>{E(n)}</b></td><td>{E(d)}</td></tr>')
    h.append('</table><h2>Comment enregistrer</h2><ul class="dots"><li>Une réplique par fichier, nommée avec le numéro du plan.</li><li>Fais 3 prises de chaque réplique avec des réglages un peu différents : je choisirai au montage.</li><li>Pas d\'effet, pas de musique : je fais le mixage (un peu d\'écho pour la voix off de Reed, écho dans la salle du conseil, effet de masque pour Doom, souffle froid pour T\'Challa).</li><li>Pour « Yibambe ! » de l\'armée, enregistre la même ligne avec 5 ou 6 voix différentes : je les superpose.</li></ul></section>')
    # Musique
    h.append('<section class="pb"><h1>La musique et le son</h1>')
    for T, film, num in ((DD,'dd',1),(SW,'sw',2)):
        h.append(f'<h2 class="mvh {film}">Teaser {num} <span>{E(T["title"].split(" — ")[0])}</span></h2><table class="ov"><tr><th>Temps</th><th>Mouvement</th><th>Ce qu\'on entend</th></tr>')
        for name, tc, mood, _ in T['movements']:
            h.append(f'<tr><td>{tc}</td><td>{E(name.split(" — ")[-1].capitalize())}</td><td>{E(mood)}</td></tr>')
        h.append(f'</table><div class="pr big {film}"><b>PROMPT SUNO</b><code>{E(T["suno"])}</code></div>')
    h.append('<p class="small">Pour la version TikTok, tu peux aussi remplacer la musique par un son tendance directement dans l\'application : garde alors seulement les voix et les bruitages que je t\'envoie.</p></section>')
    # Montage
    def short_len(T):
        d = {s[0]: s[2] for _,_,_,sh in T['movements'] for s in sh}
        return sum(d[x] for x in T['short'])
    h.append(f'''<section class="pb"><h1>Le montage et les versions</h1>
<h2>Ce que je fais quand tu m'envoies les fichiers</h2>
<ul class="dots"><li>Le montage aux minutages du kit, avec les coupes sur la musique.</li>
<li>Les noirs entre les répliques, les bandes noires du format cinéma et l'étalonnage des couleurs.</li>
<li>Les cartons, les sous-titres, les logos AVENGERS DOOMSDAY et AVENGERS SECRET WARS.</li>
<li>Le mixage : voix, musique, bruitages, silences.</li>
<li>L'export de chaque version.</li></ul>
<h2>Les versions</h2>
<table class="ov"><tr><th>Version</th><th>Format</th><th>Contenu</th></tr>
<tr><td><b>Teaser complet</b></td><td>2.39:1 dans un cadre 1920×1080</td><td>Doomsday {DD["len"]}, Secret Wars {SW["len"]}. Pour YouTube et le dossier.</td></tr>
<tr><td><b>Version TikTok Doomsday</b></td><td>9:16 · 1080×1920</td><td>{short_len(DD)} s environ : {", ".join(DD["short"])}.</td></tr>
<tr><td><b>Version TikTok Secret Wars</b></td><td>9:16 · 1080×1920</td><td>{short_len(SW)} s environ : {", ".join(SW["short"])}.</td></tr></table>
<p class="small">Pour la version verticale, je recadre au centre de l'image. Si tu veux un cadrage vertical parfait, génère aussi les plans de la version courte directement en 9:16 et garde le personnage au centre de l'image.</p>
<h2>Ce que les teasers ne montrent jamais</h2>
<p class="lead">Un bon teaser donne envie sans rien gâcher. Ces éléments sont gardés pour la salle :</p>
<ul class="dots"><li>Le visage sous le masque de Doom : le plan D21 coupe sur l'éclair, avant qu'on voie quoi que ce soit.</li>
<li>Qui monte dans le Radeau, et qui reste.</li>
<li>Ce qui arrive à Thor et à Bob. Le bras de bois n'apparaît qu'une seconde, sans explication.</li>
<li>Steve, Peggy et James à la fin du film.</li>
<li>Les Young Avengers dans Doomsday : ils restent une surprise.</li>
<li>T'Challa n'apparaît pas dans le teaser de Doomsday. Il n'arrive que dans celui de Secret Wars, comme la scène post-générique.</li>
<li>Le sort de T'Challa : on entend « Yibambe ! », jamais la suite.</li>
<li>Les derniers mots de Secret Wars.</li></ul>
<h2>La liste de contrôle</h2>
<table class="ov chk"><tr><th></th><th>Étape</th><th>Quantité</th></tr>
<tr><td>☐</td><td>Fiches personnages</td><td>{len(CHARS)}</td></tr>
<tr><td>☐</td><td>Images clés Doomsday</td><td>{nd}</td></tr>
<tr><td>☐</td><td>Images clés Secret Wars</td><td>{ns}</td></tr>
<tr><td>☐</td><td>Plans animés</td><td>{nshots}</td></tr>
<tr><td>☐</td><td>Voix créées</td><td>{len(VOICES)}</td></tr>
<tr><td>☐</td><td>Répliques enregistrées</td><td>une par ligne « SON »</td></tr>
<tr><td>☐</td><td>Musique (optionnel)</td><td>2</td></tr>
<tr><td>☐</td><td>Tout envoyé pour le montage</td><td></td></tr></table></section>''')
    h.append('</body></html>')
    open(out, 'w').write('\n'.join(h))
    print('shots', nd, ns)

if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else 'kit.html')
