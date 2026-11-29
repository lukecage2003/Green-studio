# Green Studio 3.1 — état réel (beta.30)

Décor en direct sans fond vert, téléprompteur, profils, et **montage par le texte**. Tout reste sur le téléphone.

## Lancer
`npm install && npm run dev` (HTTPS requis pour la caméra sur Android : `vite --host` + tunnel HTTPS, ou déploiement statique de `npm run build`).
`npm install` copie MediaPipe dans `public/mediapipe/` (plus de dépendance au CDN).

## App Android (APK)
- Installer : copier `GreenStudio-<version>.apk` sur le téléphone, l'ouvrir, autoriser « installer des applis inconnues » pour l'appli utilisée (Fichiers, Chrome…).
- Construire : `npm run apk` (JDK 21, SDK Android dans `$ANDROID_HOME`, clé dans `android/keystore.properties`, non versionnée).
- **Clé de signature** : toutes les mises à jour doivent être signées avec la même clé, sinon Android refuse la mise à jour (il faudrait désinstaller et les prises seraient perdues). La conserver précieusement.
- Différences avec la version web : vidéos enregistrées dans la **Galerie** (Movies › Green Studio) et **partage Android** (TikTok, Instagram, WhatsApp…) ; modèles de détourage et MediaPipe inclus (hors ligne) ; écran maintenu allumé ; portrait. « Suit mes mots » n'existe pas dans l'app (pas de reconnaissance vocale dans la WebView) : repli sur « Suit ma voix ». La transcription Whisper télécharge son modèle au premier usage.
- Projet natif : `android/` (Capacitor 8) ; plugin `GalleryPlugin.java` (MediaStore).

## Tests
- `npm test` : tests unitaires (Node 22) — 52/52.
- `npm run test:browser` (avec `npx vite --port 5173` lancé) : tests dans Chromium, caméra simulée.
  - `media.e2e` : vraie vidéo MediaRecorder → extraction audio, export avec coupe (durée exacte), annulation.
  - `live.e2e` (et `LANDSCAPE=1` : caméra limitée au 4:3 paysage) : caméra plein écran ; zone analysée par l'IA limitée au visible ; micro affiché ; changement de décor mesuré (≈ 0–1 ms) ; modèle Précis chargé en arrière-plan ; prompteur qui avance avec la voix et s'arrête au silence.
  - `app.e2e` : compte à rebours → enregistrement → aperçu → ✂ Monter → transcription (Whisper simulé) → suggestions → annuler/rétablir → coupe par sélection de mots → lecture du montage (aucune image coupée affichée, relais entre lecteurs) → sous-titres → export (durée vérifiée, sous-titres gravés vérifiés dans l'image) → réouverture (montage conservé) → Mes prises (liste, montage, suppression). `MP4=1` teste le repli temps réel.

## Fait ET testé
- `core/timeline.ts`, `core/speech-analysis.ts` : coupes non destructives, conversions de temps, suggestions (répétitions, bégaiements, faux départs, hésitations, silences).
- `core/storage.ts` + `recovery.ts` : écriture progressive OPFS en « parts » de ~5 s (crash : ≤ 5 s perdues, aucune recopie), repli IndexedDB, récupération ; prises non téléchargées reproposées, supprimées après téléchargement.
- `core/media.ts` : **export WebCodecs** (mediabunny) bien plus rapide que le temps réel, MP4/H.264 en priorité, image clé à chaque raccord, **fondus audio de 12 ms** aux raccords, écriture sur disque (OPFS) ; extraction audio en flux (jamais toute la vidéo en mémoire).
- `core/audio.ts` : rééchantillonnage, forme d'onde, fondus, découpe aux silences pour la transcription.
- `ui/quick-edit.ts` : écran Montage — lecteur qui saute les coupes, forme d'onde + timeline tactile, transcription cliquable (toucher = se placer, 2ᵉ toucher = étendre la sélection, ✂ Couper / ↺ Garder / ▶ Écouter), suggestions (Couper / Garder / Ignorer, « Appliquer les sûres », « Couper les silences »), coupe manuelle ⟦ Début / Couper ⟧, annuler/rétablir, raccourcis clavier, sauvegarde automatique, export + Télécharger / Partager.
- Détourage MediaPipe **dans un worker** (`public/seg.worker.js`) : l'IA ne bloque plus le rendu ; repli sur le thread principal.
- Icônes PWA (dont maskable) + manifest complet ; service worker (app en réseau d'abord, MediaPipe/modèles en cache).

## Nouveautés alpha.4 (testées)
- **Sous-titres animés gravés** (`core/captions.ts`) : Karaoké, Mot par mot, Encadré, Simple ; position, MAJUSCULES, couleur ; aperçu en direct sur le lecteur, même rendu qu'à l'export ; lignes courtes coupées aux pauses et fins de phrase, mots coupés exclus. Correction d'un mot mal transcrit (✎).
- **Volume optimisé** (≈ −14 LUFS, mesure à double seuil sur les seules parties conservées, plafond +12 dB, limiteur doux) — option d'export.
- **Export 720p** (fichier ~2× plus léger) — option d'export ; options mémorisées par projet.
- **✂ Bords muets** : coupe le silence avant la première et après la dernière parole (mots, ou énergie audio sans transcription).
- **Mes prises** (`ui/library.ts`) : vignettes, date, durée, taille, espace libre ; Voir / Monter / Télécharger / Supprimer ; nettoyage des prises déjà téléchargées. Les prises ne sont plus effacées à la fermeture de l'aperçu.
- **Stockage persistant** demandé au navigateur (les prises ne sont pas effacées pour faire de la place) ; si l'espace manque, la bibliothèque s'ouvre.
- **Compte à rebours 3-2-1** (toucher pour annuler) puis lancement du prompteur depuis le début, synchronisé avec l'enregistrement.

## Nouveautés alpha.5 (testées)
- **Prompteur qui suit la voix** (`core/prompter.ts`) : « Suit ma voix » (hors ligne : avance quand vous parlez, s'arrête au silence, seuil adaptatif au bruit) ; « Suit mes mots » (reconnaissance Chrome : se cale sur le mot prononcé même après un saut ou une reprise, mots lus estompés ; repli automatique) ; vitesse fixe. Liseré vert quand votre voix est détectée.
- **Détourage amélioré** : modèle **Précis** (selfie multiclasse : cheveux, visage, corps, vêtements) chargé en arrière-plan après le modèle Rapide ; réglage Auto / Précis / Rapide ; en Auto, retour en Rapide si l'appareil peine. **Masque synchronisé** : chaque image est affichée avec son propre masque (plus de « traînée » en bougeant) dès que l'IA tient 30 i/s.
- **Décors instantanés** : textures gardées sur le GPU, voisins et vignette touchée préchargés ; **fondu enchaîné** de 0,2 s.
- **Démarrage rapide** : IA préparée dès l'ouverture de la page, caméra affichée sans attendre l'IA, montage et bibliothèque préchargés.
- **Micro** : choix mémorisé, puce « 🎙 » en haut (toucher = choisir), micro branché utilisé automatiquement, retour au micro du téléphone s'il est débranché — sans couper l'enregistrement.
- **Lecture du montage sans pause** : deux lecteurs, l'un déjà calé sur la suite ; vérification image par image (`requestVideoFrameCallback`).

## 3.1.0-beta.30 — fiabilité
- **Enregistrement** : un 2ᵉ appui pendant le démarrage ne lance plus une 2ᵉ prise jamais arrêtée ; une fin de prise ratée affiche un message et ouvre « Mes prises » (prise récupérable) ; capture du canevas libérée après chaque prise.
- **Arrière-plan (web)** : la prise se met en pause et reprend au retour (plus de passage figé), chrono corrigé.
- **Micro** : changements de micro traités un par un (plus de flux micro resté ouvert après un branchement Bluetooth).
- **Montage** : sauvegardé dans IndexedDB quand le localStorage est plein (avertissement si rien n'a pu être écrit) ; montages des prises « en mémoire » purgés au démarrage.
- **Service worker** : cache de l'app par version (les anciens fichiers sont supprimés), cache séparé et conservé pour MediaPipe et les modèles, réponses partielles jamais mises en cache.
- **Transcription** : l'ancien modèle Whisper est libéré avant d'en charger un autre. **IndexedDB** : prise relue en une transaction.
- **Code** : le script de l'écran de prise est sorti de `index.html` vers `src/main.js` ; `.npmrc` (`npm ci` sans les fichiers CUDA d'onnxruntime-node).

## 3.1.0-beta.29 — bulles, double appui, silences naturels
- **Cases et bulles différenciées** : la classe « texte » du détecteur repère bulles de dialogue et cartouches ; une « case » qui est surtout une bulle est écartée (cases en trop sur le banc : 10 → 8, cases trouvées inchangées 13/16). Bulles affichées en pointillés bleus (ouverture d'une planche, correction ✎).
- **Double appui** dans la planche : zoom ×2,5 à l'endroit touché (encore une fois → plus près), ou sur la bulle touchée. Appui simple immédiat (case, ou retour à la page) ; une case absente sous le doigt → zoom à cet endroit, sans ajouter de fausse case.
- **Silences selon la ponctuation** : fin de phrase → vraie respiration gardée (×1,8 la pause du rythme), virgule → courte (×1,2), milieu de phrase → resserrée (×0,7) ; un peu plus de silence gardé après le mot qu'avant le suivant.
- **Nettoyage plus simple** : « ✨ Nettoyer tout · N défauts » en haut de l'onglet, avec « Silences seulement » et « Vérifier les raccords » ; les cartes de réglage ensuite.

## 3.1.0-beta.28 — planche en décor, détection des cases par IA
- **La planche devient le décor** (plus de rectangle par-dessus l'image) : vous êtes devant, détouré ; toucher une case → **le décor zoome dessus** en douceur ; toucher à nouveau → page entière ; ‹ › → case suivante / précédente puis page suivante ; une **case large** est parcourue en **panoramique** (zoom sur sa hauteur, glissement de gauche à droite). Le zoom passe par le cadrage du décor (même moteur, web et Android) : il est **gravé dans la prise**, rien à rejouer au montage. À la fermeture, décor et cadrage d'origine reviennent. Planche chargée en pleine définition (4096 px) avec mipmaps (nette en vue d'ensemble comme en gros plan).
- **Détection des cases par IA sur le téléphone** (`src/core/panelsml.ts`) : détecteur YOLO26-nano, page entière + moitiés haute et basse agrandies, combiné à une détection par segments droits (bordures) qui comble les trous et redécoupe les blocs incertains. Banc d'essai sur 5 vraies planches modernes (Black Panther, Hank Pym, Daredevil, Justice League, Wakanda) : **13 cases trouvées sur 16** (4 sur 16 avec la méthode précédente). Une case non trouvée sous le doigt : zoom sur la zone touchée. Corrections (✎) et analyses mémorisées par planche.
  - Modèle : [leoxs22/manga-panel-detector-yolo26n](https://huggingface.co/leoxs22/manga-panel-detector-yolo26n) (Leandro Narosky), export ONNX [mednasserallah/manga-panel-detector-yolo26n-onnx](https://huggingface.co/mednasserallah/manga-panel-detector-yolo26n-onnx), licence Apache-2.0 (`public/models/panels-yolo26n-LICENSE`), entraîné sur le jeu de données Manga109-s. Utilisé sans modification.
- « ✂ Découper en cases » (montage) utilise la même détection.

## 3.1.0-beta.27 — détection des cases toutes formes
- **Nouvelle détection des cases** (`src/core/panels.ts`, idées des détecteurs par contours réécrites ici) : fond de page suivi depuis les bords (un ciel blanc ou une bulle **dans** une case ne casse plus la case), ouverture morphologique (les ponts fins à travers une gouttière sont coupés), composantes connexes (cases **penchées, trapèzes, mises en page en tourniquet** sans gouttière traversante), coupe au « col » quand une **bulle déborde sur la gouttière** et relie deux cases, ancienne découpe en secours pour les grandes zones, fond de page clair ou **noir**, ordre de lecture **occidental ou manga**. Le contour réel des cases non rectangulaires est gardé (le toucher choisit la bonne case le long d'une diagonale).
  - Testé sur 6 planches difficiles générées (biais, tourniquet, bulle qui déborde, ciel blanc, fond noir, manga).
- **Correction des cases** dans la planche en direct (✎) : cases numérotées ; toucher une case la retire, glisser en dessine une ; ⇄ sens manga. Les cases détectées s'affichent 3 s à l'ouverture d'une page.
- **Express → TikTok** (réglage de l'Express) : à la fin, TikTok s'ouvre avec la vidéo, légende copiée.

## 3.1.0-beta.26 — planche en direct, nouveaux visuels
- **📖 Planche en direct** (bouton en haut de l'écran de tournage) : choisissez une ou plusieurs planches ; les cases sont détectées toutes seules (`src/core/panels.ts`, découpe sur les gouttières). La planche s'affiche en haut de l'image, en entier ; **toucher une case → zoom dessus**, toucher à nouveau → page entière, ‹ › → case précédente / suivante puis page suivante. Pendant la prise, chaque geste est noté : à l'ouverture du montage, la planche est **rejouée à l'identique** (mêmes zooms aux mêmes instants, mêmes position et taille qu'à l'écran), avec des glissements fluides d'une case à l'autre.
- **✂ Découper en cases** (Habillage, sur une image) : parcours automatique page entière → chaque case.
- **⚡ Échelle de puissance**, **🪐 Carte du multivers**, **🔢 Chiffre clé** (le nombre défile), **⚠️ Alerte spoiler**, **📚 Fin de série** (Partie 1 / 2 / 3), **📄 Planche** (mode d'affichage : 2 à 4 images en page de BD, cases révélées une à une, vous en médaillon).
- **Couleur par personnage** (Sous-titres) : « Venom » violet, « Carnage » rouge… dans les sous-titres, les noms, l'échelle de puissance et le multivers ; mémorisé pour toutes les vidéos.
- **Décors animés** (réglages du décor) : Cosmos, Multivers, Labo — vidéos de 6 s en boucle parfaite, générées sur le téléphone (`src/ui/animdecor.ts`).
- Repérés dans la voix : « 13,8 milliards d'années » → chiffre clé ; « attention spoilers sur … » → alerte ; deux univers ou plus → carte du multivers.
- Tests : 50 unitaires ; `presenter.e2e` (tournage → zoom sur une case → montage → export, pixels vérifiés) et `animdecor.e2e`.

## 3.1.0-beta.25 — expliquer les concepts
- **🔗 Relations** : schéma de bulles reliées par des flèches qui apparaissent une à une (« Force Phénix → Jean Grey → Dark Phoenix »), dernier élément mis en valeur.
- **🔀 Divergence** : ligne temporelle qui se sépare (« point de divergence ; branche A ; branche B »), point lumineux « DIVERGENCE ».
- **✅ À retenir** : carte récapitulative, proposée à partir des concepts, univers, sources et classements déjà à l'écran.
- **🔦 Projecteur** (Annoter) : tout s'assombrit sauf le détail entouré du doigt ; le cercle se resserre en entrant.
- **📚 Source** repérée dans la voix : « Amazing Spider-Man #300 », « Amazing Spider-Man numéro 300 », « le numéro 252 d'Amazing Spider-Man ».
- **Habillage sonore** (export, activé par défaut) : whoosh à l'arrivée des images, « pop » discret sur les titres, impact grave sur l'accroche et les chapitres. Sons générés par l'appli (`src/core/sfx.ts`) : aucun fichier, aucun droit.
- 48 tests unitaires ; `workflow.e2e` couvre schéma, divergence, « À retenir » et source.

## 3.1.0-beta.24 — pensé pour les théories et le storytelling
- **Vrai / faux retiré** (création, détection et rendu ; les anciens projets s'ouvrent sans).
- **Concept** 💡 : « c'est quoi la Force Phénix ? », « qu'est-ce que le multivers », « on appelle ça… » → le terme s'affiche en grand (libellé modifiable : Concept, Artefact, Dimension…).
- **Repère** 📅 : une année dite seule → pastille « ÉPOQUE 1962 » ; « Terre-616 » → pastille « UNIVERS ». Plusieurs années rapprochées → frise (inchangé).
- **Nom avec les images** : les images de la banque placées automatiquement affichent leur nom (« Le Gant de l'Infini ») ; modifiable avec 🏷 sur chaque image.
- Tout reste tiré de ce que vous dites : rien n'est inventé.
- **Correctif raccords** : avec un bruit de fond continu, la finition pouvait rendre au montage un morceau d'un mot à couper (« vais vais ») ; le mot coupé reste maintenant entièrement dans la coupe, sauf chevauchement des horaires de la transcription où le mot gardé reste protégé. Mesures sur les vraies prises inchangées (0 attaque, 0 chute rognée).

## 3.1.0-beta.23 — workflow
- **Habillage dit à voix haute** (Habillage → « ✨ Repéré dans ce que vous dites », et l'Express) : « numéro 3, Venom » / « à la troisième place, Venom » → classement ; « vrai ou faux : … » → quiz (réponse lue dans « c'est vrai / c'est faux » dit ensuite) ; au moins deux années dites à moins de 25 s d'écart → frise. Rien n'est inventé : tout vient de la transcription.
- **Vérification express des raccords** (bouton « Raccords ») : 1 s avant / 1 s après chaque coupe, enchaînés automatiquement ; « Annuler la coupe » d'un geste, « ↺ » pour revoir.
- **Publier sur TikTok** (fin d'export) : légende + hashtags copiés, puis la vidéo s'ouvre directement dans TikTok (sinon la feuille de partage). Hashtags locaux : noms propres d'abord.
- Test navigateur `workflow.e2e` ; 48 tests unitaires.

## 3.1.0-beta.22 — raccords au millimètre, visuels « pro »
- **Raccords au millimètre** (`refineCuts`) : après le recalage sur le silence (10 ms), chaque bord est fini à l'échantillon : la chute du mot gardé avant la coupe n'est jamais rognée (on attend le retour au bruit de fond, 35 ms au moins), l'attaque du mot suivant est protégée (25 ms avant le début d'énergie, consonnes « p, t, k » comprises), et le bord est posé sur un passage par zéro (pas de clic). Appliqué à « Tout supprimer », à l'Express et aux coupes une par une.
  - Mesuré sur deux vraies prises (`scripts/cut-quality.ts`) : attaques rognées 2 → 0 et 4 → 0, chutes rognées 2 → 0 et 2 → 0, raccords bruyants 4 → 1 et 4 → 3 (les restants : bruit de pièce continu).
- **Respirations** : souffle audible entre deux phrases détecté et proposé à la coupe (type « Respiration »).
- **Express : finition automatique** (réglable dans Nettoyage) : fin en boucle, texte d'accroche, question de fin, et en option la phrase la plus forte rejouée en ouverture.
- **Nouveau système visuel** : verre dépoli réel (l'image derrière est floutée à l'export), typographie Inter, ombres douces au lieu des contours noirs, titres qui se révèlent mot à mot sur ressort, mot fort en couleur. Refaits : bandeau, chapitre, frise, accroche, question de fin, classement, vrai / faux (anneau fin, chiffres légers, réponse ✓ / ✕), barre de progression, étiquettes Avant / Après.
- **Sous-titres « Pro »** (par défaut pour les nouveaux projets) : blanc net, mot dit en couleur, mots à venir en transparence, jaune par défaut.

## 3.1.0-beta.21 — rétention TikTok
- **Accroche** (onglet Nettoyage) : note sur 100 des 2 premières secondes (blanc avant le premier mot, salutation, « euh », phrase trop longue, rien d'intrigant) ; « Couper le blanc du début » en un geste ; jusqu'à 3 phrases plus fortes de la vidéo proposées pour ouvrir (rejouées au début).
- **Texte d'accroche géant** (🅰) : 1,8 s au début, pop sur ressort ; avec une phrase rejouée en ouverture, il s'affiche pendant cette ouverture.
- **Fin en boucle** (🔁) : coupe net sur le dernier mot et démarre sans blanc, pour que TikTok enchaîne la relecture.
- **Rythme visuel** (Habillage) : passages de plus de 3,5 s sans rien de nouveau à l'écran, en rouge sur la timeline, à toucher pour y aller.
- **Classement** 🏆 (« #3 Venom »), **Vrai / Faux** ❓ (affirmation, « VRAI OU FAUX ? », compte à rebours 3-2-1, tampon de la réponse avec flash), **Question de fin** 👇 (dernière question dite, sinon « Et vous, vous en pensez quoi ? »).
- **Emojis dans les sous-titres** (mort 💀, secret 🤫, pouvoir 💪, explosion 💥…), qui sautent au-dessus du mot.
- **Barre de progression** fine en haut (activée par défaut) et **looks** Ciné / Comics / Noir & blanc, visibles dans l'aperçu et gravés à l'export.
- Tests : 46 unitaires, `viral.e2e` (export réel : barre de progression, accroche géante).

## 3.1.0-beta.20 — 100 % TikTok
- **Bulles et fiche personnage retirées** (les anciens projets qui en contenaient s'ouvrent sans elles).
- **Zones TikTok** (Habillage → 📱) : l'aperçu montre ce que l'appli TikTok recouvre (onglets en haut, boutons à droite, légende en bas). Tout ce que Green Studio place reste en dehors : bandeau en haut sous les onglets, sous-titres remontés (66 % de la hauteur), « moi en petit » à gauche, incrustation et étiquettes Avant / Après sous les onglets.
- **Export TikTok uniquement** : toujours en 9:16, MP4 H.264 ; une vidéo horizontale est posée sur un fond flouté. Plus de choix 1:1 / 16:9.
- **Publication TikTok** : légende de 150 caractères qui finit par une question, 5 hashtags (3 sur le sujet + #comics #pourtoi), textes de couverture courts ; la couverture est en 1080×1920 avec le texte dans la partie visible de la grille du profil.
- **Design** : outils d'habillage en tuiles, onglet « Nettoyage », fiches d'image plus lisibles (réglages pleine largeur, animations en bande défilante), fenêtre d'export « Exporter pour TikTok » plus claire.

## 3.1.0-beta.19
- **Images animées** (Habillage → chaque image ou extrait) : glisse de gauche, glisse de droite, monte, zoom, pop, tourbillon, flotte, tremble, panoramique → / ←. Entrée sur un ressort amorti (léger rebond), sortie automatique dans le sens du mouvement ; la personne reste visible derrière. Toucher une animation la rejoue dans l'aperçu ; même rendu à l'export.
- **Avant / Après** (mode d'affichage) : deux images côte à côte (« Comic » / « Film », étiquettes modifiables), rideau qui s'ouvre vers le milieu, pastille « VS ».
- **Fiche personnage** : carte avec le nom et des lignes « champ : valeur » qui apparaissent une à une.
- **Frise chronologique** : ligne qui se trace et dates qui apparaissent l'une après l'autre (« 1962 Création ; 1984 … »).
- **Effets aux coupes** (export) : coup de zoom, flash blanc ou glissé.
- **Format d'export** : original, 9:16, 1:1 ou 16:9 ; si le format diffère de la vidéo, elle est posée sur un fond flouté (flou obtenu par une mini-copie agrandie : quasi gratuit en calcul).
- Test navigateur `anim.e2e` (export réel : animation, avant / après, fiche, frise, 16:9) ; 44 tests unitaires.

## 3.1.0-beta.18
- **Analyse d'une vraie vidéo envoyée** (17 s, 24,8 i/s, son correct) : un **voile sombre rectangulaire** autour de la personne. Deux causes possibles, corrigées :
  - une pièce sombre teintée de bleu pouvait être prise pour un « vrai fond bleu » (incrustation par couleur activée à tort) : la détection exige maintenant un fond éclairé et très coloré (web et natif) ;
  - dans une pièce sombre, l'IA donne au fond une confiance de 0,2 à 0,5 au lieu de 0 : ce plancher est mesuré à chaque image et le seuil de détourage relevé d'autant (web et natif).
- **✏️ Annoter** : flèche (tracée du départ vers le détail) ou cercle façon feutre, 5 couleurs, dessinés progressivement à l'écran ; ajustables dans Habillage.
- **💥 Onomatopées** : BAM ! POW ! BOOM ! WHAM ! ZAP ! SNIKT ! THWIP !… (ou la vôtre) dans une explosion de BD qui « pope » et tremble ; « Placer les onomatopées dites » les pose seules sur les mots prononcés (« boum », « bam », « pow »…).
- **🖼 Miniature** (✍️ Publication) : image à la tête de lecture + grand titre blanc / jaune, enregistrée dans la Galerie (Images › Green Studio).
- **Assistant fond vert** (Check studio) : avec un vrai fond vert, mesure de l'éclairage gauche / droite / haut / bas et conseil (« le côté gauche est plus sombre : ajoutez de la lumière à gauche »).
- Testé : `tests/browser/marks.e2e.cjs` (onomatopée et flèche gravées dans l'export, miniature), unitaires (détection stricte, plancher du masque, conseils fond vert, onomatopées dites).

## 3.1.0-beta.17
- **Export plus rapide** (mesuré sur 25 s en 1080×1920 30 i/s, mêmes fichiers en sortie) : sans habillage 8,4 → 5,7 s (−32 %), sous-titres + zooms 11,8 → 9,1 s (−23 %), voix studio 15,1 → 10,0 s (−34 %).
  - Son et image traités en parallèle (l'encodeur matériel du téléphone n'attend plus la voix studio).
  - Morceaux consécutifs décodés en un seul passage, sans repartir d'une image clé à chaque coupe ; l'image qui couvre le début d'un morceau est conservée (corrige un défaut trouvé par `app.e2e` sur source à faible débit d'images).
  - Journal : chaque export note son mode (rapide / temps réel), sa durée et la cause d'un éventuel repli.
- **Montage redessiné** : une seule barre d'outils en bas (icônes + libellés : Scinder, Supprimer/Restaurer, Nettoyer, Pause + zoom, Insérer, Bandeau, Voix studio, Publication, Bords muets, Zooms, Sauter coupes) ; statut dans la ligne de lecture ; zoom de la timeline sur la timeline ; bouton ⌃ pour agrandir la zone de travail (vidéo réduite). Zone de travail 196 → 279 px sur un écran de S25 (plus avec ⌃).
- Corrigé : le texte n'était pas visible juste après la transcription (onglet déjà défilé).
- **Comics** : 📖 Chapitre (carton plein écran « PARTIE 2 · … ») et 💬 Bulle (citation façon comic, avec qui parle) dans Habillage.

## 3.1.0-beta.16
- **Analyse d'une vraie vidéo envoyée** : export de 0,6 s (11 images) à ~16 i/s, son quasi muet (crête −46 dBFS). Le nettoyage, sans parole, avait tout coupé.
- **Garde-fou du nettoyage** : s'il resterait moins de 1,5 s, ou presque rien sans parole détectée, rien n'est coupé et un message explique pourquoi (micro coupé ou trop loin). L'Express exporte alors la prise entière. Testé (`express.e2e`, prise muette).
- **Alerte son faible** à la fin d'une prise (niveau maximal suivi pendant l'enregistrement), notée dans le journal.
- **Moteur natif plus fluide** : le détourage reçoit une copie réduite (~640 px, NV21) au lieu de l'image 1920×1080 complète (le modèle travaille en 256×256) : bien moins de conversion par image. Compilé ; gain à mesurer sur le téléphone (compteur i/s du moteur natif).
- **Parcours de cases** (comics) : sur une image ou un extrait inséré, « 🔍 Zoomer / cases » › touchez chaque case puis « ＋ Case suivante » : page entière 0,8 s, puis chaque case (glissement 0,6 s, ~2,2 s par case), extrait allongé automatiquement. Testé (`comics.e2e` : pixels de la page, de la case 1 puis de la case 2 dans l'export).

## 3.1.0-beta.15
- **⏸ Pause + zoom** (montage) : arrêt sur image à la tête de lecture (2 s, réglable 0,5–8 s dans Habillage), avec zoom progressif vers le détail touché du doigt (pincer ou curseur, 1,2–4×). Aperçu figé puis reprise ; export : l'image figée est insérée (son coupé), la vidéo s'allonge d'autant.
- **Extraits vidéo insérés : « Figer ici » + zoom** sur un détail ; **zoom aussi sur les images** (case de comic…). Même outil de cadrage, rectangle = ce qui sera visible.
- **Loupe de l'aperçu** : pincer / double-tap pour inspecter l'image (jusqu'à 5×), sans effet sur l'export.
- **Encodeur matériel** demandé à l'export quand le téléphone l'accepte (vérifié avant).
- Corrigé : à l'export, les extraits vidéo insérés étaient dessinés avec une méthode qui n'accepte pas les images de mediabunny.
- Testé : `tests/browser/freeze.e2e.cjs` (pixels exportés : avant / pendant l'arrêt zoomé et figé / après ; extrait figé et zoomé ; loupe) + unitaires du cadrage.

## 3.1.0-beta.14
- **Mes mots** (onglet Texte) : dictionnaire personnel (un ou plusieurs mots → bonne écriture), appliqué après chaque transcription et aux sous-titres ; corriger un mot avec ✎ propose de l'y ajouter. Testé (`tools.e2e`, unitaires).
- **Boucles de Whisper** : mesuré sur une vraie prise, une amorce à peine différente (ou enrichie du vocabulaire personnel) fait boucler le décodage (« voilà » ×200, 40 s perdues). Le vocabulaire n'est donc PAS ajouté à l'amorce ; le décodage s'arrête dès qu'une boucle démarre (`guardLoops`, transformers.js ne transmettant pas `stopping_criteria` pour Whisper) et le passage est retranscrit en classique.
- **Express plus rapide** : le modèle de transcription est préchargé dès l'aperçu de la prise (seulement s'il est déjà sur le téléphone ; mémoire rendue après 2 min sans usage) ; le worker traite ses messages un par un.
- **Faux départs jugés par l'IA du téléphone** : avant « Tout supprimer », Gemini Nano (s'il est disponible) confirme ou non jusqu'à 5 débuts de phrase abandonnés (8 s au plus) ; sans lui, ils restent de simples suggestions. Question et lecture de la réponse testées ; l'appel lui-même n'est pas testable hors téléphone.
- **Accroche en ouverture** (✍️ Publication › 🎣) : la phrase d'accroche est rejouée au tout début de la vidéo exportée (`intro` dans `exportEdited`). Testé : durée exportée = montage + accroche.
- **Sous-titres : mots forts en couleur** (noms propres hors début de phrase, chiffres, « Mes mots »), option dans l'onglet Sous-titres.
- **Banque d'images** (Habillage) : une image ou un extrait par mot-clé, placé en incrustation quand le mot est dit (bouton, et automatiquement en Express). Testé.
- **Sauvegarde des réglages** (Réglages › Assistance) : profils, modèles d'émission, tics, « Mes mots »… dans un fichier JSON ; restauration. Les vidéos, décors et images de la banque ne sont pas inclus.

## 3.1.0-beta.13
- **Vérifié avec Whisper small** (le modèle utilisé sur le téléphone) dans l'app, sur deux vraies prises, mot pour mot + « Tout supprimer » : 25 s → 19 s (10 coupes) et 14 s → 6 s (4 coupes), tous les vrais mots gardés dans le texte.
- **Mots étirés recalés** (`tightenWords`) : quand Whisper étire un mot sur l'hésitation qui le précède, son début est recalé sur sa vraie position dans le son (ancien début gardé dans `pre`). Avant, le mot gardait son son mais disparaissait du texte et des sous-titres (« Ça », « C'est », « Si »).
- **Miettes supprimées** : un morceau gardé de moins de 0,15 s entre deux coupes, sans mot, est coupé aussi (plus de « clic »).
- **Zooms dynamiques actifs par défaut**, avec au moins 1,2 s entre deux changements (pas d'effet stroboscopique quand les coupes sont serrées).
- **Sous-titres** : virgules de fin retirées, « … » ignoré.
- `tests/browser/asr-real.e2e.cjs` sert les modèles par un miroir local (`gs.asrHost`), choix du modèle par `ASR_MODEL`.

## 3.1.0-beta.12
- **Transcription mot pour mot** (par défaut, option « Mot pour mot » dans l'onglet Texte) : Whisper est amorcé avec un court texte plein d'hésitations, ce qui l'incite à ÉCRIRE les « euh », répétitions et faux départs au lieu de les effacer. transformers.js ne gérant pas l'amorce pour l'horodatage par mot, elle est retirée des séquences et de l'attention croisée avant l'alignement (`src/core/verbatim.ts`) ; si un passage décroche (écho de l'amorce, texte qui s'arrête avant la fin de la parole), il est retranscrit sans amorce.
- **Vérifié avec la vraie transcription de l'app** (worker transformers.js + Whisper ONNX, dans Chromium) sur une vraie prise : `tests/browser/asr-real.e2e.cjs` (modèles servis en local : `ASR_MODELS=… ASR_VIDEO=… npm run test:asr`). Mot pour mot : « je le tourne, bon, je n'ai pas trop de lumière, donc, excuse-moi, mais là, voilà, ici » (classique : « je ne le tourne pas trop du mien, mais là vous voyez ici ») ; « Tout supprimer » : 13 coupes / −4 s au lieu de 9 / −3 s.
- Bancs d'essai : `scripts/asr-bench.ts` (transcription, même code que l'app, en Node) et `scripts/clean-bench.ts` (nettoyage → audio monté).
- Recalage des coupes borné par les mots gardés voisins (« bon, je n'ai » ne perd plus le « je »). « … » noté par Whisper = hésitation coupée. Phrase abandonnée suivie d'un tic (« Et si l'étoile, bon, … ») proposée.

## 3.1.0-beta.11
- **Montage au plus près, vérifié sur de vraies prises.** Banc d'essai : transcription Whisper small (mêmes poids que l'app, via faster-whisper) de deux vraies prises, détection, application des coupes, puis retranscription mot pour mot de l'audio monté.
  - Whisper « avale » les hésitations, répétitions et faux départs en étirant le mot suivant (« j'ai » de 0,9 s, « ici » de 1,1 s) : nouvelle détection de la **parole avalée** (le vrai mot est en fin de plage, coupe sur la dernière pause ou le dernier creux marqué d'énergie). Résultat : « et si l'étoil, bon » et « voilà, voilà » retirés.
  - **Bords de coupe recalés sur le silence** (trames de 10 ms) : une coupe qui finit avant un mot ne s'en approche jamais, une hésitation s'étend vers le silence qui l'entoure.
  - Élisions recollées (« j » + « 'ai »), génériques inventés par Whisper (« Sous-titres réalisés par la communauté d'Amara.org ») et boucles retirés.
  - Tics isolés ajoutés : donc, bon, alors, enfin, mais bon.
  - Moins de coupes à tort : « début de mot répété » n'est plus qu'une suggestion (coupait « je comprends », « Si »).
  - Rythme **Dynamique par défaut** : silences > 0,3 s retirés, 0,1 s de respiration gardée (comme Rescript).
  - L'amorce « verbatim » de Whisper a été évaluée puis écartée : avec transformers.js, elle fait dérailler le décodage des segments courts (mesures publiées par le projet Rescript).

## 3.1.0-beta.10
- **Vrai fond vert / bleu** (Réglages › Vrai fond vert : Auto / Toujours / Jamais, et Tolérance) : incrustation par la couleur sur le principe du filtre Chroma Key d'[OBS Studio](https://obsproject.com/kb/chroma-key-filter) (distance de chrominance moyennée 3×3, bord adouci, retrait du reflet vert sur la peau), avec le détourage IA comme garde-fou autour de la personne. Fond uni vert ou bleu détecté automatiquement (≈ 1 s), couleur suivie en continu (éclairage inégal). Moteurs web et natif. Vérifié en navigateur sur une image de test réaliste (fond vert éclairé de façon inégale + grain) ; shader natif validé (GLSL ES 3.00) ; tests unitaires de la détection.
- **⚡ Express** (après une prise) : transcription → nettoyage → modèle d'émission → export → Galerie, en un geste ; si la transcription échoue, la vidéo est exportée sans nettoyage. Testé : `tests/browser/express.e2e.cjs`.
- **Rythme** (Suggestions) : Posé / Naturel / Dynamique, inspiré d'[auto-editor](https://github.com/WyattBlue/auto-editor) (seuil de silence + marge gardée). Naturel (par défaut) : silences > 0,7 s ramenés à 0,3 s (avant : seulement > 1,5 s) ; Dynamique : > 0,35 s ramenés à 0,12 s, façon TikTok. Mémorisé dans les modèles d'émission.

## 3.1.0-beta.9
- **Timeline de dérush** (montage) : vue d'ensemble ou zoom (pincer, ＋/−, ⤢ Tout) avec tête de lecture fixe au centre ; glisser pour défiler ; forme d'onde fine et mots sous l'onde ; ✂ Scinder (calé automatiquement entre deux mots) ; toucher un clip → 🗑 Supprimer, toucher une coupe → ↺ Restaurer ; poignées pour rogner / rallonger un clip ; tout est annulable. Testé : `tests/browser/derush.e2e.cjs` + tests unitaires (clips, scission, rognage sans toucher aux voisins).
- **Mots parasites** : nouvelle détection acoustique des « euh » que Whisper efface (voyelle tenue ≥ 0,25 s) dans les blancs et collés au début ou à la fin d'un mot anormalement long ; tics de langage en plusieurs mots (« du coup », « en fait », « tu vois », « genre », « quoi » en fin de phrase…) retirés quand ils sont isolés par une pause ou une virgule, simplement proposés sinon ; liste personnelle modifiable (Suggestions › Mes tics de langage). Calibré sur de vraies prises (0 à 12 détections/min, spectrogrammes vérifiés) ; tests unitaires (dont absence de fausses alertes sur une parole normale).
- **Décors** : appui long → mode édition façon iPhone (tremblement, ✕ pour supprimer avec « Annuler » 5 s, glisser pour réordonner, OK) ; ordre et suppressions conservés ; les décors de base peuvent aussi être retirés. Testé : `tests/browser/decor.e2e.cjs`.

## 3.1.0-beta.8
- **Plateau 3D** (Réglages › Plateau 3D, 0 = coupé) : le décor glisse à l'opposé de la tête et grossit un peu quand on s'approche, comme une caméra qui suit. Amorti en ~0,25 s quel que soit le débit d'images, jamais de bord visible. Web et natif. Testé : `tests/browser/stage.e2e.cjs` (sens, amplitude ~3 %, bornes, désactivation).
- **« Je reprends »** : dite pendant la prise (suivie d'une pause), la commande retire la tentative en cours et la commande elle-même au nettoyage (« on recommence », « coupez »… aussi). Retour immédiat « Reprise notée » si la reconnaissance vocale native tourne. Tests unitaires (vraie reprise, phrase normale non touchée, « coupez » en fin).
- **Check studio** (Réglages › Vérifier, et automatique une fois par session si problème) : contre-jour, visage sombre ou surexposé, bruit de fond, tête coupée, décentrée, trop loin ou trop près. Vérifié sur une vraie photo (contre-jour et haut coupé détectés).
- **Bilan de la prise** (onglet Suggestions) : note sur 100, débit en mots/min, tics, silences, reprises, comparaison avec vos 10 dernières prises, conseils.
- **✍️ Publication** : 3 titres, description, hashtags et phrase d'accroche. Gemini Nano sur le téléphone (ML Kit GenAI Prompt API) quand l'appareil le permet, sinon version locale par mots-clés. Copier / Partager. La version locale est testée ; Gemini Nano n'a pas pu être essayé ici (S25 non listé explicitement par Google, à vérifier sur l'appareil).
- Android 8.0 minimum (exigé par ML Kit GenAI).

## 3.1.0-beta.7
- **Sous-titres en anglais** (onglet Sous-titres › 🇬🇧) : Whisper traduit l'audio sur l'appareil, phrase par phrase, puis les mots sont répartis dans le temps (animation karaoké approximative). Les coupes s'appliquent aussi. Enchaînement testé avec un Whisper simulé (takes.e2e) et répartition testée en unitaire. Le vrai modèle n'a pas pu être essayé ici (Hugging Face inaccessible depuis l'environnement de test).
- **Assembler des prises** (Mes prises › ＋ sur chaque prise, dans l'ordre voulu › Assembler) : une seule vidéo, raccords sans clic, chaque image tenue jusqu'à la suivante, puis ouverture du montage. Testé : `tests/browser/assemble.e2e.cjs` (durée = somme exacte, son synchronisé).
- Les modèles d'émission retiennent aussi la langue des sous-titres.

## 3.1.0-beta.6
- **Habillage** (onglet du montage) : images et extraits vidéo insérés en plein écran, en incrustation ou « moi en petit » (Ken Burns, fondus), bandeaux titres en verre sombre. Aperçu identique à l'export. Testé : `tests/browser/dress.e2e.cjs`.
- **Flou d'arrière-plan** : nouveau décor « Flou » = votre vrai fond flouté (effet portrait), moteurs web et natif. Vérifié en navigateur sur une vraie image ; shader natif compilé (GLSL ES 3.00), pas encore essayé sur S25.
- **Modèles d'émission** : style des sous-titres, zooms, voix studio, volume et bandeau d'ouverture enregistrés et réappliqués, avec application automatique aux nouvelles vidéos. Testé (dress.e2e).
- **Préparation Play Store** : écran d'accueil en 3 pages (autorisations expliquées), politique de confidentialité (`public/privacy.html`, aussi dans Réglages), fiche boutique FR/EN et checklist (`docs/play-store/fiche.md`), bundle AAB signé (`gradle bundleRelease`).
- Remarque : le test `live.e2e` (prompteur avec micro simulé) échoue de temps en temps, déjà avant ces changements : le micro simulé est instable sous émulation GPU.

## 3.1.0-beta.5
- **Contours fins (cheveux)** : filtre guidé (He et al.) sur le GPU, dans les deux moteurs — le masque de l'IA (256×256) est affiné en suivant la luminosité de l'image en pleine résolution (6 passes ≤ 960 px, textures demi-flottantes ; repli automatique). Vérifié sur la vraie scène (train, contre-jour) : bord des cheveux naturel au lieu d'un escalier de blocs. Réglage « Contours fins ».
- **Teinte du décor** : le visage prend légèrement la couleur et la clarté moyennes du décor (teinte bornée ±15 %, luminosité −15/+20 %) ; décors vidéo suivis ; réglage dans Visage. Vérifié sur la vraie scène.
- **Prompteur « suit mes mots » hors ligne en natif** : reconnaissance vocale d'Android sur l'appareil (Android 12+), relance continue, repli sur « suit ma voix » si le micro est occupé.
- **Interface « verre sombre »** (esprit iOS actuel) : capsules et feuilles flottantes translucides avec liseré lumineux, partout (caméra, réglages, aperçu, montage, bibliothèque).
- Shaders natifs (rendu + filtre guidé) vérifiés par compilation GLSL ES 3.00.

## 3.1.0-beta.4
- **Voix studio** (`core/voice.ts`) : coupe-bas 80 Hz → débruitage RNNoise (réseau de neurones, WASM, hors ligne, 48 kHz) → égaliseur de voix (−2 dB à 300 Hz, +2,5 dB à 3,2 kHz) → compresseur 3:1 avec expandeur sous −50 dBFS → gain automatique (même niveau de voix qu'en entrée, mesuré pendant la parole). En flux, synchrone avec l'image. Mesuré sur deux vraies prises : bruit de fond −12 et −9 dB, écart voix/bruit +11 et +5 dB, voix au même niveau (−1,5 / −3,9 dB). Option d'export (activée par défaut) ; écoute avant/après (« 🎙 Voix studio » dans le montage).
- **Zooms dynamiques** : 1× / 1,12× (centré sur le visage) à chaque coupe et fin de phrase ; aperçu dans le lecteur, appliqués à l'export.
- **Déclencheur toujours centré en bas** : chaque bouton du bas a sa colonne (le bouton pouvait glisser) ; vérifié dans 5 états de l'écran.

## 3.1.0-beta.3
- **Meilleure prise** (`core/takes.ts`) : la transcription est alignée sur le script du prompteur (programmation dynamique tolérant les reprises, les mots sautés et les erreurs de transcription) ; pour chaque phrase, la prise la plus complète est gardée (la plus récente à égalité), les essais ratés, reprises et hors-script sont retirés, les phrases non dites sont signalées. Intégrée à « ✨ Nettoyer » si la prise suit le script (≥ 40 % des mots reconnus) ; bouton « 🎬 Meilleure prise » et bilan dans Suggestions. Testé : unitaire + `takes.e2e` (prise réelle, Whisper simulé).
- **Export exact avec une source saccadée** : durée de chaque image bornée au segment conservé (la dernière image débordait au-delà de la coupe ; +0,5 s observé). Testé à 4 et 30 i/s.
- **Journal de diagnostic** : erreurs, alertes et événements clés gardés sur le téléphone (200 dernières entrées) ; plantages natifs enregistrés et relus au démarrage suivant ; Réglages › Assistance › Partager (fichier .txt) ; version affichée.

## 3.1.0-beta.2
- **Nettoyage automatique** : « ✨ Nettoyer automatiquement » (aperçu) = transcription + suppression de tous les défauts détectés (bégaiements, y compris ceux effacés par Whisper ; « euh » ; répétitions ; faux départs ; silences longs ; bords muets). Option « Supprimer automatiquement les défauts » (activée par défaut) à la fin de chaque transcription ; « ✨ Tout supprimer » dans Suggestions. Une seule action : ↶ annule tout. Seuil de confiance 0,5 (les suggestions plus incertaines restent proposées). Testé (app.e2e).
- **Moteur natif** (compilé, non testé sur appareil) : décors vidéo animés (MediaPlayer → texture externe → décor, avec fondu) ; réduction du bruit (source micro « communication » d'Android) ; micro branché/débranché détecté et utilisé automatiquement.

## 3.1.0-beta.1 — moteur vidéo natif Android (compilé, NON testé sur appareil : pas d'émulateur ici)
- `android/…/StudioEngine.java` : caméra **CameraX** (16:9, 1080×1920 portrait) → détourage **ML Kit Selfie Segmentation** (sur l'appareil, mode flux) → composition **OpenGL ES 3** (même rendu que la version web : contours affinés, anti-halo, ombre, lumière, peau, chaleur, décor avec fondu) → aperçu sur une `SurfaceView` sous la page (transparente sur le viseur) et enregistrement **MP4 matériel** (MediaRecorder, entrée Surface, H.264 + AAC, micro choisi).
- Image et masque issus de la MÊME image caméra (aucun décalage) ; lumière auto (contre-jour) avec exposition CameraX ; vumètre et prompteur « suit ma voix » alimentés par le micro natif.
- `StudioPlugin.java` : pont avec la page (démarrage, réglages, zone du viseur, décor, micros, enregistrement). La prise MP4 est copiée par morceaux dans « Mes prises » ; montage et export inchangés.
- Sécurité : erreurs natives interceptées (l'app ne se ferme pas) → bascule automatique sur le moteur web pour la session ; choix « Moteur : Natif / Web » dans Réglages.
- Shader natif vérifié par compilation GLSL ES 3.00 (WebGL2) ; APK limité à ARM 64 bits (56 Mo).
- Limites : volume du micro non appliqué en natif (« Volume optimisé » à l'export).

## Correctif alpha.10 (d'après la vidéo alpha.9 : plus aucun gel, 27,9 i/s — mais masque corrompu sur le S25)
- **Masque corrompu** (fond du train conservé, rayures horizontales) : préchauffage sur image factice 256×256 supprimé (ajouté en alpha.8 ; sur le GPU du téléphone, le modèle restait calé sur ce format).
- **Garde-fou** : sortie du modèle anormale pendant ≈ 1,5 s (masque « tout personne » ou rayures : sauts entre lignes > 3× les sauts entre pixels voisins) → détourage relancé automatiquement, même pendant une prise. Seuils vérifiés : masques réels ≈ 0,7–1 (aucune fausse alerte), masques corrompus simulés ≈ 27–31.

## Nouveautés alpha.9 (testées sur une vraie scène : enregistrement de la caméra du S25, contre-jour dans un train)
- **Lumière auto** : corrige le contre-jour (fond réel plus clair que le visage) et les scènes très sombres, sans jamais viser une luminosité fixe (le teint est respecté) ; exposition du capteur si la caméra le permet (`exposureCompensation`), sinon courbe numérique douce ; curseur Lumière ±.
- **Peau** (lissage qui préserve contours, yeux et lunettes) et **Chaleur** ; appliqués au sujet seulement ; enregistrés dans les profils.
- Miniature de la dernière prise sur le bouton « Mes prises » ; vibrations (déclencheur, compte à rebours, objectifs, décors).
- Vérifié sur image fixe de la scène réelle : main dans les cheveux, lunettes, écouteur et cheveux bien détourés (Rapide et Précis).

## Nouveautés alpha.8 (d'après la 2e vidéo : gels de 0,8 s et 0,5 s, disparition du sujet, cadrage trop serré, liseré clair)
- **Plus de gel ni de disparition au changement de modèle** : chaque modèle est préparé et préchauffé dans un worker séparé, puis échangé d'un coup ; jamais de préparation pendant une prise (reportée à la fin, annulée si elle avait commencé) ; mesures ignorées le temps de se stabiliser (plus d'aller-retour Précis ↔ Rapide).
- **L'image n'attend plus l'IA** : si le masque tarde (> 45 ms), l'image est affichée avec le dernier masque.
- **Masque vide ponctuel ignoré** (quelques images) quand une personne était là.
- **Cadrage façon objectifs iPhone** pour les caméras 4:3 : 0,4 (tout le champ), 0,7 (par défaut), 1× (plein cadre) ; image calée en bas du cadre, décor au-dessus ; choix mémorisé.
- **Bords sans liseré** : estimation de la couleur du vrai fond (fenêtre, mur clair) autour du sujet ; les pixels de bord de cette couleur sont retirés et les autres « dé-mélangés ».

## Nouveautés alpha.7 — interface inspirée d'iOS
- **Viseur toujours exactement 9:16** (avant : étiré sur les écrans allongés comme le S25) ; la vidéo enregistrée est toujours en 9:16, quelle que soit la caméra.
- Écran caméra façon Appareil photo : barre du haut (Réglages, statut, Prompteur, micro), carrousel de décors, déclencheur, Mes prises, retournement de caméra.
- Réglages en feuilles iOS (poignée, OK, groupes, interrupteurs, sélecteurs segmentés) ; réglages techniques rangés dans « Réglages avancés ».
- Accueil, aperçu, montage et Mes prises dans le même style (barres de navigation, listes groupées) ; police Inter incluse (hors ligne).
- Correctif : icônes de l'app (générateur cassé à l'alpha.6).

## Nouveautés alpha.6 (d'après l'échantillon 720p/15 i/s fourni)
- **Plein écran** : l'image caméra remplit toujours le cadre 9:16 (avant : réduite pour tenir entière → silhouette dans une bande, coupée net). Bords adoucis si l'on dézoome.
- **Caméra négociée** : plusieurs formats essayés (portrait 1080p, sens capteur/écran, 1440p), ≥ 24 i/s demandés même dans la pénombre ; format retenu mémorisé ; affiché dans la pastille IA.
- **Détourage plus fin** : seule la zone visible de la caméra est envoyée à l'IA (≈ 1,8× plus de détails avec une caméra 4:3 recadrée).
- **Qualité** : 1080p par défaut, option 1440p ; débits fixes (enregistrement 14 Mbit/s en 1080p, 20 en 1440p ; export 12 Mbit/s en 1080p au lieu de ~1,6).
- **Transcription** : modèle Whisper **small** (bien plus fidèle en français) automatiquement avec WebGPU, base sinon ; choix manuel small/base/tiny ; replis automatiques.
- **Bégaiements que Whisper efface** (`analyzeAudio`) : voix sans mot transcrit entre deux mots (« je-je », « euh ») ; mot anormalement long avec coupure interne (« p… présenter ») → seul le début répété est proposé à la coupe.

## Fait mais NON testé ici (pas de réseau vers huggingface.co, pas de téléphone)
- Transcription Whisper réelle (`workers/transcribe.worker.ts`, modèle `onnx-community/whisper-base_timestamped`, WebGPU → WASM). Le worker se charge et gère l'échec réseau proprement ; le résultat réel reste à vérifier sur l'appareil.
- Note : Whisper omet souvent les « euh » ; les silences, répétitions et faux départs restent détectés.
- Export rapide d'un MP4 H.264 : le Chromium de test ne décode pas le H.264 (Chrome Android, si) ; testé avec WebM, le repli temps réel prend le relais sinon.

## Reste à faire
- Test complet sur Galaxy S25 (procédure des 17 points).
- « Suit mes mots » : la reconnaissance vocale de Chrome partage le micro avec l'enregistrement ; sur certains Android elle peut être refusée → repli automatique sur « Suit ma voix » (à vérifier sur le S25).
- Le repli export temps réel (navigateurs sans WebCodecs) n'inclut ni sous-titres ni volume optimisé (signalé à l'écran).
