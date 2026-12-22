# Avengers : Doomsday — ma version

Un scénario de long métrage écrit en français. C'est une adaptation originale inspirée de *Secret Wars* (1984 et 2015), de *VisionQuest* et de *Spider-Man : Brand New Day*. Il dure environ 2 h 50 et fait 163 pages, en cinq actes, avec un prologue et une scène post-générique.

Texte de démonstration écrit à titre personnel, sans but commercial. Les personnages et l'univers Marvel appartiennent à leurs ayants droit.

## Les documents à lire

| Fichier | Contenu |
|---|---|
| `pdf/Avengers-Doomsday-Secret-Wars-pitch-deck-v2.pdf` | Le pitch deck des deux films en 16 diapositives (format 16:9), avec les titres dans le style des logos (*Doomsday* en vert métal, *Secret Wars* en rouge-orange) : le projet, « Tout meurt » / « Tout vit », chaque film (accroche, question, quatre moments, structure), les arcs sur deux films, les fils qui les relient, les intentions et ce qui est prêt. |
| `pdf/Avengers-Doomsday-Secret-Wars-kit-production-teasers-v7.pdf` | Le kit de production des deux teasers (28 pages). Il explique comment tout faire avec Google Flow (Veo) et Nano Banana, avec un budget de crédits plan par plan pour chaque teaser. Il s'ouvre sur une analyse du teaser d'Infinity War (rythme, son, techniques de dialogue, façon de filmer), puis l'applique en cinéma réaliste 2.39:1. Doomsday (2 min 18, 30 plans) est construit autour de « Tout meurt ». Secret Wars (2 min 20, 30 plans) est construit autour de « Debout », avec seulement des répliques du scénario ; T'Challa n'y est qu'une silhouette. Les voix sont générées par l'IA (voix originales). Fiches personnages, musique, montage et versions TikTok. Les versions précédentes sont dans `pdf/archives/`. |
| `video/Avengers-Doomsday-Secret-Wars-teaser-typographique-v2.mp4` | Le teaser typographique des deux films (1 min 38, 1920×1080, sans son), avec les titres dans le style des logos : de « Tout meurt. » à « Tout vit. », avec les répliques clés et les deux titres. |
| `video/Avengers-Doomsday-teaser-maquette-v1.mp4` | La maquette du teaser de Doomsday (2 min 20, 1920×1080, sans son) : le minutage exact des 30 plans, avec une carte par plan qui sera remplacée par la vraie image, le titre et le carton final. |
| `pdf/Avengers-Doomsday-dossier-presentation-v3.pdf` | Le dossier de présentation en 3 pages : accroche, fiche, quatre moments forts (dont le visage sous le masque), résumé avec Cassie et les Young Avengers, intention d'auteur et annonce de *Secret Wars*. C'est le document à montrer en premier. La ligne d'auteur de la couverture est à remplir à la main. |
| `pdf/Avengers-Doomsday-scenario-final-v20.pdf` | Le scénario complet, dans sa dernière version. |
| `pdf/Avengers-Doomsday-dossier-final-v18.pdf` | Le dossier final de travail : les moments qui marquent, les coupes, le minutage, les personnages, les douze places, la continuité, les changements et les décisions. |
| `pdf/Avengers-Secret-Wars-dossier-presentation-v1.pdf` | Le dossier de présentation de *Secret Wars* en 3 pages : accroche, fiche, quatre moments forts, résumé des cinq actes, intention d'auteur. C'est le document à montrer en premier pour la suite. La ligne d'auteur est à remplir à la main. |
| `pdf/Avengers-Secret-Wars-scenario-v5-2h50.pdf` | Le scénario complet de *Secret Wars*, v5 : cinq actes et la scène post-générique, 2 h 50 avec titre et générique. T'Challa vient de la même Terre que Reed : le Wakanda y vivait caché, il a étudié à l'étranger avec Reed et Victor ; le dernier soir, il est sorti du Wakanda pour aller aider Reed, et c'est pour ça qu'il est le seul survivant. |
| `pdf/Avengers-Secret-Wars-sequencier-v3.pdf` | Le séquencier de *Secret Wars*, mis à jour sur le scénario v4 : les 97 scènes regroupées en 31 séquences, avec leurs temps forts et ce que chaque séquence fait avancer. |
| `pdf/Avengers-Secret-Wars-plan-scene-par-scene-v9.pdf` | Le plan scène par scène de *Secret Wars*, mis à jour sur le scénario v4 : 97 scènes en cinq actes et une scène post-générique, avec le minutage mesuré de chacune et les fils tenus (Young Avengers, T'Challa, Bob, le Radeau…). |
| `pdf/Avengers-Secret-Wars-roadmap-v17.pdf` | La roadmap v17 de la suite, *Avengers : Secret Wars* : toutes les décisions validées, la bible de Battleworld et la police des Gobelins, Sentry à la place de Thanos, la confrontation Reed et Doom, T'Challa roi des morts, le plan de Reed et T'Challa avec le rôle de chaque personnage, une trame en cinq actes, les sacrifices et les points à valider. Ce qui n'a pas été décidé par l'auteur est marqué « proposition ». |
| `pdf/archives/` | Toutes les versions précédentes, étape par étape (audit, bible, plan, rapports, anciennes versions du scénario). |

## Les sources

- `source/scenario.html` : le prologue et les actes I et II, au format HTML.
- `source/e4/*.txt` : l'acte III (`a3.txt`), l'acte IV (`a4a`, `a4b`), l'acte V (`a4c`, `a4d`) et la scène post-générique. Ils sont écrits dans un format simple :
  - `= ` : en-tête de scène ;
  - `@Nom: (didascalie) réplique` : dialogue ;
  - `— ` : temps fort ;
  - `>> ` : transition ;
  - toute autre ligne : action.
- `source/gen_full.py` : assemble les deux parties dans `full.html`, le scénario complet.
- `source/presentation.html` : la source du dossier de présentation.
- `source/sw_presentation.html` : la source du dossier de présentation de *Secret Wars*.
- `source/pitch_deck.py` : génère `source/pitch_deck.html`, la source du pitch deck.
- `source/logo.css` et `source/fonts/` : le style des titres façon logo (police libre Saira, licence OFL), commun au teaser et au pitch deck.
- `source/kit_teasers/` : le kit de production des teasers ; `kit_data.py` contient les plans, prompts, personnages et voix, `build_kit.py` produit le HTML (rendu en PDF avec Playwright).
- `source/montage/montage.py` : le montage automatique des teasers (`python3 montage.py dd DOSSIER SORTIE`). Il prend les plans `D01.mp4`…, les voix `voix/D02_reed.mp3`… et `musique.mp3`, et sort la version cinéma 2.39:1 et la version TikTok. Un plan absent est remplacé par une carte.
- `source/teaser/teaser.html` : l'animation du teaser (une fonction `render(t)` par instant) ; `source/teaser/render.js` en tire les images, assemblées ensuite en MP4 avec ffmpeg.
- `source/roadmap17.html` : la source de la roadmap v17 de *Secret Wars* ; `source/sw_docs/build_docs.py` génère, à partir de `plan_data.py`, `seq_data.py` et des minutages de `source/sw_timing.json`, le plan (`source/sw_plan.html`) et le séquencier (`source/sw_seq.html`) (les versions précédentes sont dans `pdf/archives/`).
- `source/sw_e/a1.txt` à `a5.txt` : les cinq actes de *Secret Wars*, dans le même format, avec en plus `!! ` pour un carton ; `source/sw_script.py a1 a2 a3 a4 a5` les met en page dans `source/sw_scenario.html`.
- `source/annexes/` : les sources HTML des documents de travail.
- `outils/` : les scripts de modification (`e9.py` à `e38.py`), le calcul de la durée (`std.py`, `timing.py`) et la génération du dossier (`dossier.py`). Leurs chemins pointent vers l'ancien dossier de travail et sont à adapter avant de les relancer.
- `historique/versions-precedentes.tar.gz` : toutes les anciennes versions des sources.

## Refaire le PDF du scénario

```
cd source
python3 gen_full.py
```

Ouvrir ensuite `full.html` dans un navigateur et l'imprimer en PDF, au format A4.
