# Cartographie figée des captures — Guides multilingues LotoExpert

Source canonique machine : [`capture-manifest.json`](capture-manifest.json) (version `1`, alignée sur [`schema.json`](schema.json) `v2`).
Nombre exact : **47 captures uniques par langue** (29 écrans complets + 18 vignettes graphiques), reproduites à l’identique dans les **13 langues** pour **Windows** et **Android**.

---

## 1. Règles globales

- **Application de référence** : `YvanF1.LotoExpert 1.1.13.0` (Microsoft Store officiel sous Windows ; build release/Play installée sous Android).
- **Thème** : **Clair** (`light`) systématiquement pour toutes les captures de guide (les visuels sombres de la landing page restent intacts).
- **Destination** : `assets/<lang>/guide/` (`win-*.webp` pour Windows, `android-*.webp` pour Android).
- **Fichier obsolète** : `win-settings.webp` n’est plus référencé par `schema.json` ni par les catalogues.
- **Info-bulles** : `noHoverTooltips = true` (curseur déplacé hors de toute zone interactive avant capture).
- **Compte démo prod** : `YvanF1@gmail.com` — conserver intacts les 4 tickets de démonstration (2 EuroMillions + 2 Eurojackpot, dont 2 gagnants non encaissés) afin d’afficher `Tickets (2)` et `2 gains à vérifier` dans chaque langue.
- **Anonymisation OCR (`maxAllowedLeaks = 0`)** :
  - Sous-chaînes interdites : `yvan`, `gmail`, `caruso`, `laptop`, `s24`, `sm-s`.
  - Remplacer l’email personnel et les noms d’appareils par les libellés localisés définis dans `capture-manifest.json` (`placeholderEmail`, `placeholderWindowsDevice`, `placeholderAndroidDevice`).
  - Effacer proprement la mention du forfait à vie chargée dynamiquement depuis `Settings_Plan_Lifetime` dans `C:\Antigravity\Loto\src\LotoAnalyzer.Core\Localization\<lang>.json`, afin de respecter strictement le modèle public (**Free**, **Pro mensuel**, **Pro annuel avec 7 jours gratuits la première fois**).
- **Nettoyage Android** : supprimer la barre de statut / notifications en haut, la barre de navigation système en bas et la poignée latérale avant export WebP.
- **Formats & encodage WebP** (`quality = 86`, `method = 6`) :
  - `full_screen` : Windows `1280×720` (avec barre de titre composite), Android sans barres système.
  - `stat_chart_crop` : Windows `x=1.4%..98.6%`, `y0=56.8%`, `y1` auto sur bordure de carte claire (`timeline` : `y1=90.5%`), largeur cible `1200px`.
  - `checker_chart_crop` : Windows `x=50.6%..97.6%`, `y=28.5%..97.5%`, largeur cible `1000px`.

### Répartition des 13 langues

| Jeu régional | Langues | Locales |
|---|---|---|
| **EuroMillions** (4) | `fr`, `en`, `es`, `pt` | `fr-FR`, `en-GB`, `es-ES`, `pt-PT` |
| **Eurojackpot** (9) | `de`, `it`, `da`, `sv`, `no`, `pl`, `cs`, `hu`, `is` | `de-DE`, `it-IT`, `da-DK`, `sv-SE`, `no-NO`, `pl-PL`, `cs-CZ`, `hu-HU`, `is-IS` |

---

## 2. Table des 47 captures (ordre de passe unique)

### A. Assistant de configuration — `getting-started` (7)
| # | ID | Windows | Android | Format | Jeu rég. | OCR | État exact dans l’application |
|---:|---|---|---|---|:-:|:-:|:---|
| 1 | `wizard-1` | `win-wizard-1.webp` | `android-wizard-1.webp` | `full_screen` | Non | Non | Étape 1/7 : langue cible et thème Clair sélectionnés. |
| 2 | `wizard-2` | `win-wizard-2.webp` | `android-wizard-2.webp` | `full_screen` | Non | Non | Étape 2/7 : choix des pays / loteries. |
| 3 | `wizard-3` | `win-wizard-3.webp` | `android-wizard-3.webp` | `full_screen` | Oui | Non | Étape 3/7 : jeu favori (EuroMillions ou Eurojackpot). |
| 4 | `wizard-4` | `win-wizard-4.webp` | `android-wizard-4.webp` | `full_screen` | Non | Non | Étape 4/7 : présentation / préférences. |
| 5 | `wizard-5` | `win-wizard-5.webp` | `android-wizard-5.webp` | `full_screen` | Non | Oui | Étape 5/7 : simulation première connexion (email masqué si affiché). |
| 6 | `wizard-6` | `win-wizard-6.webp` | `android-wizard-6.webp` | `full_screen` | Non | Non | Étape 6/7 : Notifications & Alertes (6 catégories visibles et activées). |
| 7 | `wizard-7` | `win-wizard-7.webp` | `android-wizard-7.webp` | `full_screen` | Non | Non | Étape 7/7 : écran final Prêt. |

### B. Accueil — `home` (2)
| # | ID | Windows | Android | Format | Jeu rég. | OCR | État exact dans l’application |
|---:|---|---|---|---|:-:|:-:|:---|
| 8 | `home` | `win-home.webp` | `android-home.webp` | `full_screen` | Oui | Oui | Accueil mode compact (`Tickets (2)`, `2 gains à vérifier`). Réutilisé par `pro-faq`. |
| 9 | `home-detailed` | `win-home-detailed.webp` | `android-home-detailed.webp` | `full_screen` | Oui | Oui | Accueil mode détaillé. |

### C. Générateur — `generator` (1)
| # | ID | Windows | Android | Format | Jeu rég. | OCR | État exact dans l’application |
|---:|---|---|---|---|:-:|:-:|:---|
| 10 | `generator` | `win-generator.webp` | `android-generator.webp` | `full_screen` | Oui | Non | Zéro tooltip, ⚙️ options déployées, 5 grilles : `#1` & `#2` validées+réduites, `#3` validée+dépliée, `#4` & `#5` non validées. Réutilisé par `checker` et `tickets`. |

### D. Stratégies & Système réduit — `strategies` + `reduced-system` (3)
| # | ID | Windows | Android | Format | Jeu rég. | OCR | État exact dans l’application |
|---:|---|---|---|---|:-:|:-:|:---|
| 11 | `strategies-guide` | `win-strategies-guide.webp` | `android-strategies-guide.webp` | `full_screen` | Non | Non | Modale Guide des stratégies ouverte (catégories + cartes). |
| 12 | `strategies-detail` | `win-strategies-detail.webp` | `android-strategies-detail.webp` | `full_screen` | Non | Non | Fiche détaillée d’une stratégie ouverte (modèle historique avec exemple). |
| 13 | `strategies-reduced` | `win-strategies-reduced.webp` | `android-strategies-reduced.webp` | `full_screen` | Oui | Non | Système réduit avec garantie choisie, vivier 7–12 et grilles réduites générées. |

### E. Statistiques — `statistics` (3 écrans + 9 recadrages = 12)
| # | ID | Windows | Android | Format | Tier | Jeu rég. | État exact dans l’application |
|---:|---|---|---|---|:-:|:-:|---|
| 14 | `statistics` | `win-statistics.webp` | `android-statistics.webp` | `full_screen` | — | Oui | Vue Fréquences avec sélecteurs de jeu et période. |
| 15 | `statistics-parity` | `win-statistics-parity.webp` | `android-statistics-parity.webp` | `full_screen` | — | Oui | Vue Équilibre / Parité. |
| 16 | `statistics-ranking` | `win-statistics-ranking.webp` | `android-statistics-ranking.webp` | `full_screen` | — | Oui | Classement des numéros / comparaison de vivier. |
| 17 | `stat-chart-frequency` | `win-stat-chart-frequency.webp` | `android-stat-chart-frequency.webp` | `stat_chart_crop` | Free | Oui | Carte graphique Fréquences. |
| 18 | `stat-chart-balance` | `win-stat-chart-balance.webp` | `android-stat-chart-balance.webp` | `stat_chart_crop` | Free | Oui | Carte graphique Parité & Dizaines. |
| 19 | `stat-chart-heatmap` | `win-stat-chart-heatmap.webp` | `android-stat-chart-heatmap.webp` | `stat_chart_crop` | Pro | Oui | Carte graphique Heatmap / Carte de chaleur. |
| 20 | `stat-chart-sums` | `win-stat-chart-sums.webp` | `android-stat-chart-sums.webp` | `stat_chart_crop` | Pro | Oui | Carte graphique Sommes. |
| 21 | `stat-chart-timeline` | `win-stat-chart-timeline.webp` | `android-stat-chart-timeline.webp` | `stat_chart_crop` | Pro | Oui | Carte graphique Timeline (`y1Pct = 0.905` pour les 3 cartes d’écart). |
| 22 | `stat-chart-pairs` | `win-stat-chart-pairs.webp` | `android-stat-chart-pairs.webp` | `stat_chart_crop` | Pro | Oui | Carte graphique Paires / Affinités. |
| 23 | `stat-chart-gaps` | `win-stat-chart-gaps.webp` | `android-stat-chart-gaps.webp` | `stat_chart_crop` | Pro | Oui | Carte graphique Écarts. |
| 24 | `stat-chart-endings` | `win-stat-chart-endings.webp` | `android-stat-chart-endings.webp` | `stat_chart_crop` | Pro | Oui | Carte graphique Terminaisons. |
| 25 | `stat-chart-spread` | `win-stat-chart-spread.webp` | `android-stat-chart-spread.webp` | `stat_chart_crop` | Pro | Oui | Carte graphique Amplitude / Dispersion. |

### F. Vérificateur — `checker` (4 écrans + 9 recadrages = 13)
| # | ID | Windows | Android | Format | Tier | Toggle temp. | État exact dans l’application |
|---:|---|---|---|---|:-:|:-:|---|
| 26 | `results` | `win-results.webp` | `android-results.webp` | `full_screen` | — | Non | Vérificateur autonome (5 numéros + 2 étoiles/Euro sélectionnés). |
| 27 | `checker-from-gen` | `win-checker-from-gen.webp` | `android-checker-from-gen.webp` | `full_screen` | — | Non | Ouvert depuis Générateur (`Analyser & Modifier`), rapport historique. |
| 28 | `checker-audit` | `win-checker-audit.webp` | `android-checker-audit.webp` | `full_screen` | — | Non | Audit statistique, jauges et remplacement interactif. |
| 29 | `checker-return` | `win-checker-return.webp` | `android-checker-return.webp` | `full_screen` | — | Non | Boutons `Valider & Revenir` et `Revenir sans appliquer`. |
| 30 | `checker-chart-frequency` | `win-checker-chart-frequency.webp` | `android-checker-chart-frequency.webp` | `checker_chart_crop` | Free | Non | Panneau droit d’audit — Fréquences. |
| 31 | `checker-chart-parity` | `win-checker-chart-parity.webp` | `android-checker-chart-parity.webp` | `checker_chart_crop` | Free | Non | Panneau droit d’audit — Parité. |
| 32 | `checker-chart-radar` | `win-checker-chart-radar.webp` | `android-checker-chart-radar.webp` | `checker_chart_crop` | Pro | Non | Panneau droit d’audit — Radar. |
| 33 | `checker-chart-sums` | `win-checker-chart-sums.webp` | `android-checker-chart-sums.webp` | `checker_chart_crop` | Pro | Non | Panneau droit d’audit — Sommes. |
| 34 | `checker-chart-pairs` | `win-checker-chart-pairs.webp` | `android-checker-chart-pairs.webp` | `checker_chart_crop` | Pro | Non | Panneau droit d’audit — Paires. |
| 35 | `checker-chart-momentum` | `win-checker-chart-momentum.webp` | `android-checker-chart-momentum.webp` | `checker_chart_crop` | Pro | **Oui** | Panneau droit d’audit — Momentum *(remettre à Off après capture)*. |
| 36 | `checker-chart-gaps` | `win-checker-chart-gaps.webp` | `android-checker-chart-gaps.webp` | `checker_chart_crop` | Pro | **Oui** | Panneau droit d’audit — Écarts *(remettre à Off après capture)*. |
| 37 | `checker-chart-hits` | `win-checker-chart-hits.webp` | `android-checker-chart-hits.webp` | `checker_chart_crop` | Pro | **Oui** | Panneau droit d’audit — Hits *(remettre à Off après capture)*. |
| 38 | `checker-chart-spatial` | `win-checker-chart-spatial.webp` | `android-checker-chart-spatial.webp` | `checker_chart_crop` | Pro | **Oui** | Panneau droit d’audit — Répartition spatiale *(remettre à Off après capture)*. |

> **Toggle temporaire Vérificateur** : activer les 4 graphiques avancés (`momentum`, `gaps`, `hits`, `spatial`) dans `Paramètres → Loteries → Graphiques d’audit`, capturer, puis **remettre les 4 à Off**.

### G. Tickets — `tickets` (2)
| # | ID | Windows | Android | Format | Jeu rég. | OCR | État exact dans l’application |
|---:|---|---|---|---|:-:|:-:|:---|
| 39 | `tickets` | `win-tickets.webp` | `android-tickets.webp` | `full_screen` | Oui | Non | Tableau de bord complet (en-tête, 4 KPIs, bannière `2 gains détectés`, filtres). |
| 40 | `tickets-gain` | `win-tickets-gain.webp` | `android-tickets-gain.webp` | `full_screen` | Oui | Non | Ticket gagnant du jeu régional déplié en vert. |

### H. Historique des tirages — `draws` (3)
| # | ID | Windows | Android | Format | Jeu rég. | OCR | État exact dans l’application |
|---:|---|---|---|---|:-:|:-:|:---|
| 41 | `draws` | `win-draws.webp` | `android-draws.webp` | `full_screen` | Oui | Non | Liste chronologique du jeu régional + badge de gain. |
| 42 | `draws-period` | `win-draws-period.webp` | `android-draws-period.webp` | `full_screen` | Oui | Non | Fenêtre / filtre de période (`Année`) ouvert. |
| 43 | `draws-menu` | `win-draws-menu.webp` | `android-draws-menu.webp` | `full_screen` | Oui | Non | Menu `⋮` ouvert (`Saisir un tirage`, `Synchroniser`, `Purger`). |

### I. Compte, Synchronisation & Notifications — `account-sync` (4)
| # | ID | Windows | Android | Format | Jeu rég. | OCR | État exact dans l’application |
|---:|---|---|---|---|:-:|:-:|:---|
| 44 | `account-profile` | `win-account-profile.webp` | `android-account-profile.webp` | `full_screen` | Non | Oui | `Paramètres → Compte` : profil connecté et statut abonnement. Réutilisé par `pro-faq`. |
| 45 | `account-devices` | `win-account-devices.webp` | `android-account-devices.webp` | `full_screen` | Non | Oui | `Paramètres → Compte` : liste des appareils autorisés. |
| 46 | `account-notifications` | `win-account-notifications.webp` | `android-account-notifications.webp` | `full_screen` | Non | Oui | `Paramètres → Notifications` : catégories d’alertes. |
| 47 | `account-backup` | `win-account-backup.webp` | `android-account-backup.webp` | `full_screen` | Non | Oui | `Paramètres → Données` : sauvegarde / export / import JSON. |

### J. Mode Free & Pro — `pro-faq` (0 nouvelle capture)
Réutilise directement `win-home` (étape 1) et `win-account-profile` (étape 2).

---

## 3. Séquence d’exécution recommandée & vérifications

1. **Préparation** : basculer la langue cible, thème Clair, jeu favori (`EuroMillions` ou `Eurojackpot`).
2. **Assistant (1–7)** → **Accueil (8–9)** → **Générateur & Stratégies (10–13)** → **Statistiques (14–25)**.
3. **Vérificateur (26–38)** : activer les 4 graphiques avancés → capturer → **remettre les 4 à Off**.
4. **Tickets & Tirages (39–43)** → **Compte & Paramètres (44–47)**.
5. **Post-traitement** : conversion WebP, recadrages (`stat_chart_crop`, `checker_chart_crop`), anonymisation OCR (`leaks = 0`), suppression barres système Android.
6. **Contrôles automatisés** :
   - `python C:\Antigravity\Loto\LocalArchive\Generated\verify_capture_manifest.py`
   - `python C:\Antigravity\Loto\LocalArchive\Generated\validate_fr.py` (validation FR)
   - `python C:\Antigravity\Loto\LocalArchive\Generated\validate_site.py` (validation complète 13 langues)
