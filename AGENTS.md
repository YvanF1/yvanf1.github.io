# Modèle d’accès et d’abonnement

LotoExpert propose :
- le **mode Free** (gratuit) ;
- le **mode payant Pro** en formule **mensuelle** ou **annuelle**.

La formule **annuelle** peut proposer, **la première fois**, **7 jours gratuits** avant le passage automatique à l’abonnement payant (annulable avant la fin des 7 jours depuis le Google Play Store ou le Microsoft Store).

Toutes les pages du site et les guides multilingues doivent respecter exactement ce modèle, sans inventer d’autres formules, pass temporaires ou durées d’essai.

# Arborescence et workflow multi-langue

- Le français est publié à la racine (`index.html`, `guide/`). Les 12 autres langues (`cs`, `da`, `de`, `en`, `es`, `hu`, `is`, `it`, `no`, `pl`, `pt`, `sv`) sont sous `/<lang>/` et `/<lang>/guide/`.
- Les guides sont générés depuis `content/guides/schema.json` et `content/guides/<lang>.json` via `scripts/generate_seo_pages.py` ; ne pas éditer les pages HTML générées à la main.
- **Validation français d’abord** : lors de la création ou d’une refonte des pages, générer et valider d’abord uniquement le français (`python scripts/generate_seo_pages.py --lang fr`). Générer les 12 autres langues et le `sitemap.xml` complet uniquement après validation explicite du français.

# Exemples de loteries par langue

- **EuroMillions** (5 numéros 1–50 + 2 étoiles 1–12) : `fr`, `en`, `es`, `pt`.
- **Eurojackpot** (5 numéros 1–50 + 2 numéros Euro / étoiles 1–12) : `de`, `it`, `da`, `sv`, `no`, `pl`, `cs`, `hu`, `is`.

# Captures d’écran Android / Windows et audit

- Les captures des pages de guide utilisent **systématiquement le thème clair**.
- La section Guide est organisée en **2 catégories** :
  1. **Bien commencer** : parcours complet de l’assistant de configuration (**7 étapes** en thème clair, e-mail personnel masqué en `exemple@lotoexpert.app`, noms d’appareils génériques, étape 6 illustrant toutes les catégories de notifications) ;
  2. **Toutes les pages de l’application** : présentation et explication de chaque écran.
- **Puces numérotées 1-pour-1 (`pins`)** : chaque point explicatif d’une étape porte une puce chiffrée (`1`, `2`, `3`…) dans le texte (`<ol class="guide-points">`) reliée à une puce chiffrée identique placée sur l’élément correspondant de la capture (`schema.json` `pins`, coordonnées adaptées Windows/Android).
- **Capture Générateur (`win-generator`)** : thème clair, **zéro info-bulle au survol**, roue dentée **⚙️ options déployées**, et **5 grilles générées** dans l’état exact : **2 validées et réduites (#1, #2)**, **1 validée et développée (#3)**, **2 non validées (#4, #5)**.
- **Stratégies (`strategies`) et Système réduit vérifié (`reduced-system`)** : la page `strategies` présente les 2 étapes visuelles (Guide des stratégies + fiche détaillée) suivies du **catalogue complet des 12 stratégies** classées dans les **5 groupes exacts** de l’application avec tout leur contenu natif (`Concept`, `Mech`, `Why`, `DetailIntro`, `FictitiousHistory`, les 3 exemples numériques illustrés et `Limits` issus de `C:\Antigravity\Loto\src\LotoAnalyzer.Core\Localization\<lang>.json` via `sync_strategies_catalog.py`) et badges **Free / Pro** ; la page dédiée `reduced-system` détaille le **Système réduit vérifié** (garantie conditionnelle, vivier 7–12, grilles générées).
- **Statistiques (`statistics`)** : 3 captures dédiées en thème clair (`win-statistics`, `win-statistics-parity`, `win-statistics-ranking`) avec puces chiffrées 1-pour-1, suivies du **catalogue complet des 9 graphiques** (2 **Free** : *Fréquences* et *Parité & Dizaines* ; 7 **Pro**) extrait de `Chart_Info_*` dans `Localization\<lang>.json` via `sync_statistics_catalog.py`, chaque fiche dépliable incluant sa capture dédiée (`win-stat-chart-*`).
- **Vérificateur (`checker`)** : 5 étapes en thème clair avec puces chiffrées 1-pour-1 (`3` × 5 = `15`) couvrant la saisie complète (`win-results`), le rapport historique détaillé (`win-checker-from-gen`), l’audit visuel et le remplacement interactif (`win-checker-audit`), puis le parcours **depuis le Générateur** via « Analyser & Modifier » (`win-generator`) et le retour au Générateur (`win-checker-return`), suivies du **catalogue complet des 9 graphiques d’audit** (2 **Free** : *Fréquences* et *Parité* ; 7 **Pro**) extrait de `Audit_Info_*` dans `Localization\<lang>.json` via `sync_checker_catalog.py`, chaque fiche dépliable incluant sa capture dédiée (`win-checker-chart-*`).
- **Tickets (`tickets`)** : 3 étapes en thème clair avec puces chiffrées 1-pour-1 (`3` + `4` + `4` = `11`) : enregistrement depuis le Générateur (`win-generator`), tableau de bord complet (`win-tickets` : en-tête, synchro, 4 KPIs, bannière de gains détectés, filtres) et ticket gagnant du jeu de référence de la langue déployé (`win-tickets-gain`).
- **Tirages (`draws`)** : 3 étapes en thème clair avec puces chiffrées 1-pour-1 (`4` + `3` + `3` = `10`) : liste chronologique (`win-draws`), fenêtre de filtre par période / année (`win-draws-period`) et menu d’options `⋮` (`win-draws-menu` : *Saisir un tirage*, *Synchroniser*, *Purger*).
- **Compte, synchro & notifications (`account-sync`)** : 4 étapes en thème clair avec anonymisation stricte (e-mail `exemple@lotoexpert.app`, noms d’appareils génériques, mention « Forfait À vie » masquée) et `12` puces chiffrées 1-pour-1 (`3` × 4) : profil (`win-account-profile`), appareils autorisés (`win-account-devices`), notifications (`win-account-notifications`) et import/sauvegarde JSON (`win-account-backup`).
- **Mode Free & Pro (`pro-faq`)** : 2 étapes en thème clair (`win-home`, `win-account-profile`) avec `6` puces chiffrées 1-pour-1 (`3` + `3`) et FAQ alignée au modèle Free / Pro mensuel / Pro annuel (7j gratuits la 1re fois) ; la question sur les chances répond **« Non… et Oui… »** en restant strictement honnête et conforme aux stores (aucune prédiction ni garantie mathématique, mais mise en avant de l’organisation, des filtres, des statistiques, de la diversification, de l’anti-partage, du système réduit conditionnel et du suivi automatique des tickets).
- **Pas d’aperçu animé** dans les pages de guide (`guide-demo.webp` retiré).
- Pour la page **Accueil** (`guide/home/`), dans toutes les langues : l’**étape 1** illustre la **vue compacte** (`win-home`) et l’**étape 2** illustre la **vue détaillée** (`win-home-detailed`).
- Chaque page de guide propose le sélecteur persistant **Android / Windows** (`guide.js` + `localStorage` + paramètre `?platform=android|windows`).
- Sur mobile, supprimer tous les artefacts système en haut (barre de statut, icônes de notification), en bas (barre de navigation système) et sur les bords (poignée latérale) avant publication en WebP.
- Analyser chaque capture dans sa langue cible : jeu affiché conforme à la langue (EuroMillions ou Eurojackpot), absence de fuite d’adresse e-mail, absence d’écran vide ou d’erreur.
- **Cartographie figée des captures** : `content/guides/capture-manifest.json` (source canonique machine) et `content/guides/CAPTURE_MAP.md` (référence lisible) figent les **47 captures uniques par langue** (Windows & Android, 29 écrans complets + 18 vignettes graphiques). Toute évolution de `schema.json` ou d’un catalogue doit y être répercutée et vérifiée via `C:\Antigravity\Loto\LocalArchive\Generated\verify_capture_manifest.py`. Le fichier `win-settings.webp` est obsolète.
- Conserver les scripts de capture/audit temporaires et les rapports générés dans `C:\Antigravity\Loto\LocalArchive\Generated\`.

# Fichiers protégés et publication

- Ne pas modifier `privacy.html`, `terms.html`, `legal/**` ni `app-ads.txt` sans demande explicite.
- Respecter un ton conforme aux stores : outil d’analyse statistique et d’organisation de grilles, sans prédiction ni promesse de gain, ne remplaçant jamais le reçu officiel.
- Ne jamais exécuter `git commit` ou `git push` sans confirmation explicite de l’utilisateur.
