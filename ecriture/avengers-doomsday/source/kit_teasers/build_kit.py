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
    if snd.startswith('VALIDÉ — '):
        h += f'<div class="snd"><b>SON</b><span><span class="prop ok">VALIDÉ</span> {E(snd[9:])}</span></div>'
    elif snd.startswith('PROPOSITION — '):
        h += f'<div class="snd"><b>SON</b><span><span class="prop">PROPOSITION</span> {E(snd[14:])}</span></div>'
    else:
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
    h.append(f'''<section class="cover"><div class="ck">KIT DE PRODUCTION · v7</div>
<div class="cl">{logo("dd",150)}</div><div class="cl">{logo("sw",150)}</div>
<div class="ct">Deux teasers façon blockbuster</div>
<div class="cs">Analyse du teaser d'Infinity War · découpage plan par plan · prompts image et animation · fiches personnages · voix · musique · montage</div>
<div class="cf">Scénario original écrit par : ______________________<br><span>Fan-fiction · document de travail non commercial · personnages Marvel : leurs ayants droit</span></div></section>''')
    # Mode d'emploi
    h.append(f'''<section class="pb"><h1>Comment utiliser ce kit</h1>
<p class="lead">Ce kit te permet de fabriquer les deux teasers avec des outils d'IA. Tu génères les images et les plans ; je fais le montage, les textes, les logos et le mixage.</p>
<h2>Les cinq étapes, dans cet ordre</h2>
<ol class="steps">
<li><b>Les fiches personnages.</b> Génère d'abord une fiche par personnage (page « Fiches personnages »). Garde la meilleure image de chacun : c'est ta référence pour tout le reste.</li>
<li><b>Les images clés.</b> Pour chaque plan, colle le prompt IMAGE, ajoute le bloc STYLE du film, et joins l'image de référence des personnages présents. </li>
<li><b>L'animation.</b> Mets chaque image dans l'outil vidéo (mode « image vers vidéo ») avec le prompt ANIMATION. Les outils font souvent 5 s minimum : ce n'est pas grave, je coupe.</li>
<li><b>Les voix.</b> Crée une voix originale par personnage (page « Voix »), puis fais dire chaque réplique par l'IA, une par fichier. Tu n'as rien à enregistrer toi-même.</li>
<li><b>Le montage.</b> Envoie-moi tout. Je monte selon les minutages du kit.</li>
</ol>
<h2>Les outils</h2>
<table class="ov"><tr><th>Étape</th><th>Outils courants</th><th>Ce qui compte</th></tr>
<tr><td>Images</td><td>Nano Banana, Midjourney, Flux</td><td>Pouvoir joindre une image de référence pour garder le même visage.</td></tr>
<tr><td>Animation</td><td>Google Flow (Veo), Kling, Hailuo (MiniMax), Runway, Seedance</td><td>Le mode « image vers vidéo ».</td></tr>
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
<li>Les voix, une réplique par fichier : <code class="in">D02_reed.mp3</code>, <code class="in">S10_shuri.mp3</code>…</li>
<li>La musique si tu en as fait une.</li></ul>
<h2>Les règles</h2>
<ul class="dots">
<li>Pas de logo Marvel, pas de date de sortie, pas de visage d'acteur réel.</li>
<li>Les costumes sont décrits avec nos propres mots : les outils refusent souvent de copier les designs exacts.</li>
<li>Pas de clonage de voix d'acteurs ou de doubleurs : uniquement des voix créées de zéro.</li>
<li>Les prompts sont en anglais parce que les outils le comprennent mieux. Les répliques restent en français.</li>
<li>Les répliques marquées <span class="prop ok">VALIDÉ</span> ont été écrites pour le teaser de Doomsday et acceptées. Toutes les autres viennent des scénarios.</li></ul></section>''')
    # Google Flow
    KEY = {'dd': ['D01','D02','D06','D13','D15','D24','D25','D26','D27','D28'],
           'sw': ['S03','S04','S07','S08','S16','S17','S18','S28','S29','S30']}
    def first(t):
        t = t.split('. ')[0].rstrip('.')
        return t if len(t) < 90 else t[:87].rsplit(' ', 1)[0] + '…'
    def budget(T, film):
        rows, tot = [], 0
        for sh in gen_shots(T):
            k = sh[0] in KEY[film]
            c = 2 * 20 if k else 3 * 10
            tot += c
            rows.append((sh[0], first(sh[4]), 'Fast' if k else 'Lite', 2 if k else 3, c, k))
        return rows, tot
    h.append("""<section class="pb"><h1>Faire le teaser avec Google Flow</h1>
<p class="lead">Avec l'abonnement Google AI Pro, tu as tout ce qu'il faut : <b>Nano Banana</b> dans Gemini pour les images, et <b>Flow</b> (le modèle vidéo Veo) pour les animer. Un teaser complet tient dans les crédits d'un mois.</p>
<h2>Ce que donne l'abonnement</h2>
<table class="ov"><tr><th>Modèle dans Flow</th><th>Crédits par vidéo</th><th>Vidéos possibles par mois</th><th>Pour quoi</th></tr>
<tr><td><b>Veo 3.1 Lite</b></td><td>10</td><td>environ 100</td><td>Les plans simples et les essais.</td></tr>
<tr><td><b>Veo 3.1 Fast</b></td><td>20</td><td>environ 50</td><td>Les plans clés : visages, Doom, les grandes actions.</td></tr>
<tr><td><b>Veo 3.1 Quality</b></td><td>100</td><td>environ 10</td><td>À garder pour refaire un seul plan qui compte beaucoup.</td></tr></table>
<p>1 000 crédits par mois avec Google AI Pro. Ils ne se reportent pas au mois suivant. Les prix et la liste des modèles changent : vérifie dans Flow ce qui est proposé avant de commencer.</p>
<h2>Les étapes</h2>
<ol class="steps">
<li><b>Les fiches personnages, dans Gemini.</b> Demande à Nano Banana chaque fiche de la page « Fiches personnages ». Garde la meilleure image de chacun : elle sert de référence pour tous ses plans.</li>
<li><b>L'image de départ de chaque plan, dans Gemini.</b> Colle le prompt IMAGE du plan, puis le bloc STYLE du film, et joins la fiche du ou des personnages. Demande le format paysage 16:9.</li>
<li><b>L'animation, dans Flow.</b> Crée un projet, choisis « Frames to Video » (vidéo à partir d'une image), mets l'image de départ et colle le prompt ANIMATION. Format 16:9. Si le modèle ne propose pas de partir d'une image, colle le prompt IMAGE puis le prompt ANIMATION.</li>
<li><b>Ajoute toujours à la fin du prompt :</b> <code class="in">no dialogue, no speech, no music, no text, no subtitles</code>. Veo fabrique son propre son et peut faire parler les personnages : les voix viennent d'ElevenLabs et je fais le son au montage.</li>
<li><b>Choisis la meilleure prise,</b> télécharge-la et nomme-la avec son numéro : <code class="in">D01.mp4</code>. Envoie-la-moi : le montage la met à sa place tout de suite.</li></ol>
<p class="note">Les vidéos de Veo durent 8 s alors que nos plans en font 2 à 8. Ce n'est pas un problème : le montage garde le début. Pour un plan court, mets l'action importante dans les premières secondes, par exemple en ajoutant <code class="in">the action happens immediately</code> au prompt.</p>
<h2>Les pièges</h2>
<ul class="dots">
<li><b>Les noms Marvel.</b> Flow peut refuser « Doom », « Thor » ou « Avengers ». Les prompts du kit décrivent les personnages sans les nommer : garde-les comme ils sont.</li>
<li><b>Les visages.</b> Ne joins jamais la photo d'un acteur. Les visages viennent des fiches personnages, inventées.</li>
<li><b>Le même personnage d'un plan à l'autre.</b> Repars toujours de la même fiche. Si un visage dérive, refais l'image de départ dans Gemini plutôt que la vidéo : une image coûte bien moins cher qu'une vidéo.</li>
<li><b>Les plans à plusieurs personnages</b> (D11, D26, D30). Joins les fiches de chacun dans Gemini pour l'image de départ, puis anime-la normalement.</li>
<li><b>Une prise ratée.</b> Change une seule chose dans le prompt à la fois : le mouvement, la lumière ou le cadrage.</li></ul></section>""")
    for T, film, num, name in ((DD,'dd',1,'Doomsday'),(SW,'sw',2,'Secret Wars')):
        rows, tot = budget(T, film)
        nk = sum(1 for r in rows if r[5])
        h.append(f'<section class="pb"><h1>Le budget Flow · {name}</h1><p class="lead">{len(rows)} plans à générer. Les {nk} plans clés en Veo Fast avec 2 essais, les autres en Veo Lite avec 3 essais. Total : <b>{tot} crédits</b>, soit un mois d\'abonnement{"" if num==1 else " (le mois suivant celui de Doomsday)"}.</p>')
        h.append('<table class="ov"><tr><th>Plan</th><th>Ce qu\'on voit</th><th>Modèle</th><th>Essais</th><th>Crédits</th></tr>')
        for sid, a, m, n, c, k in rows:
            h.append(f'<tr><td><b>{sid}</b></td><td>{E(a)}</td><td>{"<b>Fast</b>" if k else "Lite"}</td><td>{n}</td><td>{c}</td></tr>')
        h.append(f'<tr><td></td><td><b>Total</b></td><td></td><td></td><td><b>{tot}</b></td></tr></table>')
        h.append('<p class="note">Ce budget prend tout le mois, sans marge. Commence par les plans clés : ce sont eux qui font le teaser. Si un plan simple réussit du premier coup, ne fais pas les autres essais : les crédits gardés serviront à refaire un plan clé. Si Veo Fast n\'est plus proposé, fais les plans clés en Lite avec 4 essais.</p></section>')
    # Analyse
    h.append("""<section class="pb"><h1>Ce qu'on apprend du teaser d'Infinity War</h1>
<p class="lead">J'ai mesuré la vidéo que tu m'as envoyée : les coupes, le volume du son seconde par seconde et chaque réplique. Voici ce qui la rend efficace, et où on le reprend dans nos deux teasers.</p>
<h2>Les chiffres</h2>
<table class="ov"><tr><th>Partie</th><th>Temps</th><th>Durée moyenne d'un plan</th><th>Ce qui se passe</th></tr>
<tr><td><b>L'ouverture</b></td><td>0:00 – 0:32</td><td>environ 5 s</td><td>L'espace, une voix off, des visages. Son bas, avec de vrais silences.</td></tr>
<tr><td><b>La menace</b></td><td>0:33 – 1:20</td><td>environ 3,5 s</td><td>Les héros se préparent, le méchant sort de l'ombre. Le son monte et ne redescend plus.</td></tr>
<tr><td><b>L'action</b></td><td>1:20 – 2:02</td><td>environ 1,5 s</td><td>Combats, armées, plan de charge. Coupes sur la musique.</td></tr>
<tr><td><b>Le titre</b></td><td>2:02 – 2:14</td><td>un seul plan</td><td>Le logo met plus de 10 s à sortir du noir.</td></tr>
<tr><td><b>La scène bonus</b></td><td>2:14 – 2:20</td><td>2 plans</td><td>3 s de silence, puis une rencontre drôle.</td></tr></table>
<p>En tout : 2 min 24, format 2.39:1, une soixantaine de plans, et seulement <b>une centaine de mots de dialogue</b>. Plus de la moitié du teaser n'a aucune voix.</p>
<h2>Les dialogues : sept techniques</h2>
<table class="ov"><tr><th>Technique</th><th>Dans Infinity War</th><th>Chez nous</th></tr>
<tr><td><b>1. Une phrase partagée</b></td><td>La mission des héros est une seule phrase, commencée par une voix et finie par une autre (0:03 – 0:28).</td><td>« Tout meurt » passe de bouche en bouche à travers tout le teaser : Reed le constate (D01), Doom s'en sert comme excuse (D14), Steve le lui renvoie comme une menace (D27). Dans Secret Wars, c'est « Debout » : Doom l'ordonne au monde (S01), Sam le demande aux vivants (S20), et les morts se lèvent (S28).</td></tr>
<tr><td><b>2. Des mots universels</b></td><td>Pas de noms, pas d'intrigue : une idée, des gens remarquables, des batailles.</td><td>Reed : « Vous. Moi. Cette planète. » (D02). Doom : « Ici, rien ne meurt. » (S08).</td></tr>
<tr><td><b>3. Le méchant parle à « toi »</b></td><td>Le méchant s'adresse à quelqu'un qu'on ne voit pas : le spectateur se sent visé.</td><td>Doom : « Tu me l'as appris, Reed. » (D13). « Je ne peux pas te rendre Franklin… » (S07).</td></tr>
<tr><td><b>4. La règle de trois</b></td><td>Trois phrases de deux ou trois mots, chacune sur un coup de musique, à 3 s d'écart (1:01, 1:04, 1:07).</td><td>Doom en trois temps, chacun sur un coup grave (D13, D14, D15). Doom : « Je ne crois pas aux morts. » / « Je n'ai rien à faire chez les morts. » / « Brûlez-le. » (S16, S17, S18).</td></tr>
<tr><td><b>5. L'appel aux armes avec une chute</b></td><td>Deux ordres militaires, puis un troisième qui surprend et récompense le fan (1:17 – 1:25).</td><td>On ne garde pas la chute drôle, pour ne pas casser la tension : Sam lance la charge d'une seule phrase (D26). Dans Secret Wars, Sam parle à une ville entière : « Je ne vous demande pas de vous battre. Je vous demande de rester debout. » (S19 – S20).</td></tr>
<tr><td><b>6. Le méchant calme pendant le chaos</b></td><td>En pleine action, le méchant reprend la parole doucement, presque amusé (1:37 – 1:49).</td><td>Doom, calme sous le ciel qui se fissure : « Il y aura un monde. Avec ceux que je choisirai. » (D25). « Ici, c'est moi qui décide de ce qui existe. » (S26).</td></tr>
<tr><td><b>7. La scène bonus drôle</b></td><td>Après le titre, deux groupes qui ne se connaissent pas se rencontrent (2:16).</td><td>Doomsday garde la tension : un face-à-face Reed et Doom (D30). Secret Wars aussi : Doom et Reed seuls sur la colline (S31).</td></tr></table>
<p class="note">Un détail utile pour nous : presque toutes les répliques sont en <b>voix off</b>, posées sur des images où personne ne parle. On voit rarement des lèvres bouger. C'est parfait pour l'IA : la synchronisation des lèvres est le point faible des outils vidéo. Nos découpages font pareil, sauf pour quelques plans courts.</p>
<h2>La façon de filmer</h2>
<ul class="dots">
<li><b>L'ouverture dans l'espace.</b> Un plan presque immobile sur le bord d'une planète, avec un reflet de soleil (0:00 – 0:05). → D01, D05, S02.</li>
<li><b>Les contre-jours.</b> Visages à moitié dans l'ombre, lumière chaude derrière les personnages (0:05). → D02, D07.</li>
<li><b>La menace hors champ.</b> On montre la réaction avant le danger : les poils du bras de Peter qui se dressent dans le bus, puis seulement la ville (0:48 – 0:56). → D06 (la foule lève la tête), D17, S20 (la foule sur le pont), S28 (les morts regardent quelqu'un hors champ).</li>
<li><b>Les plans de groupe symétriques.</b> Les héros alignés sur des marches, face caméra (0:46). → D03, S28.</li>
<li><b>Le méchant qui sort du noir.</b> Écran presque noir, puis un lent travelling avant jusqu'au gros plan (vers 1:08 – 1:15). → D13, S16.</li>
<li><b>Les inserts de mains.</b> Un gant qui se referme dit le pouvoir mieux qu'une explication. → D15, D23, S17.</li>
<li><b>L'échelle.</b> Vues aériennes de villes et d'armées pour montrer l'enjeu (0:56, puis 1:55 – 1:58). → D03, D18, D20, D24, D25, S02, S19, S22, S28.</li>
<li><b>Le plan de charge au téléobjectif.</b> Une ligne de héros court vers la caméra, l'arrière-plan écrasé, au ralenti (1:59 – 2:02). → D26, S29.</li>
<li><b>Le son.</b> D'abord bas avec de vrais silences (vers 0:18, 0:26 et 0:29), puis un volume plein à partir de 0:32, qui ne retombe qu'une fois : le silence avant la scène bonus (2:14). → la colonne « Ce qu'on entend » de nos découpages.</li></ul>
<h2>Ce qu'on ne reprend pas</h2>
<ul class="dots"><li>Le logo du studio et la date de sortie.</li><li>Le défilé d'images des anciens films : nous n'avons pas d'anciens films à montrer.</li><li>Les répliques elles-mêmes : nos teasers reprennent les techniques, pas les phrases.</li></ul></section>""")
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
<li><b>La scène bonus.</b> Après le titre, une dernière réplique, inquiétante : un face-à-face entre Reed et Doom dans les deux teasers.</li></ol>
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
    h.append('<section class="pb"><h1>Les voix</h1><p class="lead">Les voix sont faites par l\'IA, pas par toi. Dans ElevenLabs, utilise « Voice Design » : tu décris la voix et l\'outil en crée une nouvelle. Une voix par personnage, réutilisée dans les deux teasers. Ensuite, tu colles chaque réplique dans « Text to Speech » avec la bonne voix.</p><table class="ov"><tr><th>Personnage</th><th>Description de la voix (à traduire en anglais dans l\'outil si besoin)</th></tr>')
    for n, d in VOICES:
        h.append(f'<tr><td><b>{E(n)}</b></td><td>{E(d)}</td></tr>')
    h.append('</table><h2>Comment faire dire les répliques à l\'IA</h2><ul class="dots"><li>Colle une seule réplique à la fois, sans le nom du personnage ni les indications entre parenthèses : seulement les mots entre « ».</li><li>Pour le ton, ajoute un mot entre crochets au début, en anglais : <code class="in">[calm]</code>, <code class="in">[whispers]</code>, <code class="in">[tired]</code>, <code class="in">[shouting]</code>. L\'IA le joue sans le lire.</li><li>Pour un « (un temps) », coupe la réplique en deux fichiers : je mets le silence au montage.</li><li>Génère chaque réplique 3 fois : je choisirai la meilleure au montage. Nomme les fichiers avec le numéro du plan : <code class="in">S16_doom_1.mp3</code>.</li><li>Pas d\'effet, pas de musique : je fais le mixage (un peu d\'écho pour la voix off de Reed, effet de masque pour Doom, haut-parleur pour Sam en S19 – S20, souffle froid dans la cité des morts).</li><li>Les cris de la foule (S20) et les coups des morts sur le sol (S28) ne sont pas des répliques : ce sont des bruitages, je m\'en occupe.</ul></section>')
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
<ul class="dots"><li>Le visage sous le masque de Doom : le plan D28 coupe sur l'éclair, avant qu'on voie quoi que ce soit.</li>
<li>Qui monte dans le Radeau, et qui reste.</li>
<li>Ce qui arrive à Thor et à Bob. Le bras de bois n'apparaît qu'une seconde, sans explication ; l'ombre géante coupe avant d'agir.</li>
<li>Qui est la forme verte sous la pluie, et de quel côté elle se bat.</li>
<li>Qui est sur le trône au sommet de l'arbre des mondes.</li>
<li>Steve, Peggy et James à la fin du film.</li>
<li>Les Young Avengers dans Doomsday : ils restent une surprise.</li>
<li>T'Challa : il n'est dans aucun des deux teasers à visage découvert. Dans Secret Wars, on ne voit qu'une silhouette encapuchonnée, de dos, sans voix.</li>
<li>Qui mène l'armée des morts : on ne l'entend jamais, et « Yibambe ! » reste pour le film. Les morts ne parlent pas, ils frappent le sol.</li>
<li>Le visage sous le masque : le masque tombe dans l'herbe (S30), on ne voit pas de qui.</li>
<li>Ce qui arrive à l'arbre, à Ben et à Bob : chaque plan coupe avant la fin.</li>
<li>La réponse de Reed après « Oui » : le bonus coupe au noir.</li></ul>
<h2 style="break-before:page">La liste de contrôle</h2>
<table class="ov chk"><tr><th></th><th>Étape</th><th>Quantité</th></tr>
<tr><td>☐</td><td>Fiches personnages</td><td>{len(CHARS)}</td></tr>
<tr><td>☐</td><td>Images clés Doomsday</td><td>{nd}</td></tr>
<tr><td>☐</td><td>Images clés Secret Wars</td><td>{ns}</td></tr>
<tr><td>☐</td><td>Plans animés</td><td>{nshots}</td></tr>
<tr><td>☐</td><td>Voix créées</td><td>{len(VOICES)}</td></tr>
<tr><td>☐</td><td>Répliques générées par l'IA</td><td>une par ligne « SON »</td></tr>
<tr><td>☐</td><td>Musique (optionnel)</td><td>2</td></tr>
<tr><td>☐</td><td>Tout envoyé pour le montage</td><td></td></tr></table></section>''')
    h.append('</body></html>')
    open(out, 'w').write('\n'.join(h))
    print('shots', nd, ns)

if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else 'kit.html')
