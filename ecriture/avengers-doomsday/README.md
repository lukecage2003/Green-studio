# Avengers : Doomsday — ma version

Un scénario de long métrage écrit en français. C'est une adaptation originale inspirée de *Secret Wars* (1984 et 2015), de *VisionQuest* et de *Spider-Man : Brand New Day*. Il dure environ 2 h 50 et fait 163 pages, en cinq actes, avec un prologue et une scène post-générique.

Texte de démonstration écrit à titre personnel, sans but commercial. Les personnages et l'univers Marvel appartiennent à leurs ayants droit.

## Les documents à lire

| Fichier | Contenu |
|---|---|
| `pdf/Avengers-Doomsday-dossier-presentation.pdf` | Le dossier de présentation en 2 pages : accroche, fiche, trois moments forts, résumé et intention d'auteur. C'est le document à montrer en premier. |
| `pdf/Avengers-Doomsday-scenario-final-v20.pdf` | Le scénario complet, dans sa dernière version. |
| `pdf/Avengers-Doomsday-dossier-final-v18.pdf` | Le dossier final de travail : les moments qui marquent, les coupes, le minutage, les personnages, les douze places, la continuité, les changements et les décisions. |
| `pdf/Avengers-Secret-Wars-scenario-v4-2h50.pdf` | Le scénario complet de *Secret Wars*, v4 : cinq actes et la scène post-générique, 2 h 50 avec titre et générique. T'Challa vient de la même Terre que Reed : le Wakanda y vivait caché, il a étudié à l'étranger avec Reed et Victor ; le dernier soir, il est sorti du Wakanda pour aller aider Reed, et c'est pour ça qu'il est le seul survivant. |
| `pdf/Avengers-Secret-Wars-sequencier-v2.pdf` | Le séquencier de *Secret Wars* (étape 5) : les 54 séquences détaillées en temps forts, avec les répliques qui donnent le ton et ce que chaque scène change. C'est une proposition à valider avant l'écriture. |
| `pdf/Avengers-Secret-Wars-plan-scene-par-scene-v8.pdf` | Le plan scène par scène de *Secret Wars* (étape 4) : 54 scènes en cinq actes et une scène post-générique, avec le minutage visé (≈ 2 h 50) et les fils tenus. C'est une proposition à valider. |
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
- `source/roadmap17.html` : la source de la roadmap v17 de *Secret Wars* ; `source/sw_plan.py` génère `source/sw_plan.html`, le plan scène par scène, et `source/sw_seq.py` génère `source/sw_seq.html`, le séquencier (les versions précédentes sont dans `pdf/archives/`).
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
