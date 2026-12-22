# Avengers : Doomsday — ma version

Un scénario de long métrage écrit en français. C'est une adaptation originale inspirée de *Secret Wars* (1984 et 2015), de *VisionQuest* et de *Spider-Man : Brand New Day*. Il dure environ 2 h 48 et fait 156 pages.

Texte de démonstration écrit à titre personnel, sans but commercial. Les personnages et l'univers Marvel appartiennent à leurs ayants droit.

## Les documents à lire

| Fichier | Contenu |
|---|---|
| `pdf/Avengers-Doomsday-dossier-presentation.pdf` | Le dossier de présentation en 2 pages : accroche, fiche, trois moments forts, résumé et intention d'auteur. C'est le document à montrer en premier. |
| `pdf/Avengers-Doomsday-scenario-final-v10.pdf` | Le scénario complet, dans sa dernière version. |
| `pdf/Avengers-Doomsday-dossier-final-v8.pdf` | Le dossier final de travail : les moments qui marquent, les coupes, le minutage, les personnages, les douze places, la continuité, les changements et les décisions. |
| `pdf/archives/` | Toutes les versions précédentes, étape par étape (audit, bible, plan, rapports, anciennes versions du scénario). |

## Les sources

- `source/scenario.html` : le prologue et les actes I et II, au format HTML.
- `source/e4/*.txt` : l'acte III (`a3.txt`), l'acte IV (`a4a` à `a4d`) et la scène post-générique. Ils sont écrits dans un format simple :
  - `= ` : en-tête de scène ;
  - `@Nom: (didascalie) réplique` : dialogue ;
  - `— ` : temps fort ;
  - `>> ` : transition ;
  - toute autre ligne : action.
- `source/gen_full.py` : assemble les deux parties dans `full.html`, le scénario complet.
- `source/presentation.html` : la source du dossier de présentation.
- `source/annexes/` : les sources HTML des documents de travail.
- `outils/` : les scripts de modification (`e9.py` à `e21.py`), le calcul de la durée (`std.py`, `timing.py`) et la génération du dossier (`dossier.py`). Leurs chemins pointent vers l'ancien dossier de travail et sont à adapter avant de les relancer.
- `historique/versions-precedentes.tar.gz` : toutes les anciennes versions des sources.

## Refaire le PDF du scénario

```
cd source
python3 gen_full.py
```

Ouvrir ensuite `full.html` dans un navigateur et l'imprimer en PDF, au format A4.
