# Journal des modifications (Changelog)

Toutes les modifications notables apportées à ce projet sont documentées dans ce fichier.

Le format est basé sur [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/).
Les numéros de version correspondent aux versions de la bibliothèque **OpenTURNS** utilisées lors de chaque année universitaire à SupGalilée (Université Sorbonne Paris Nord, option Mathématiques Appliquées et Calcul Scientifique).

## [Non publié] - 2026-2027

Préparation de l'année universitaire 2026-2027, basée sur OpenTURNS 1.28.

### Ajouté
- Migration vers **OpenTURNS 1.28** (environnement local `supgalilee2627` sous Python 3.12).
- Workflow GitHub Actions (`.github/workflows/ci.yml`) pour l'intégration continue.
- Parallélisation matricielle sous GitHub Actions répartissant l'évaluation des 84 carnets et 3 scripts sur 3 chaînes équilibrées de façon mathématiquement optimale (temps maximal réduit à 115 s CPU par exécuteur).
- Parallélisation multi-processus de la suite de tests unitaires via `ProcessPoolExecutor` (avec support de l'option `-j / --jobs`).
- Détection dynamique du nombre total de cœurs disponibles sur la machine locale via `nproc`.
- Mesure du temps réel (*wall-clock time*) dans `tests/run-all.sh` et calcul du nombre de processeurs effectifs mobilisés et du taux d'efficacité du parallélisme dans `tests/print-durations.py` via l'option `--wall-clock`.
- Programme de contrôle statique des conventions de nommage (`tests/check-naming-conventions.py`) vérifiant l'absence d'espaces blancs, le format des chapitres et l'intitulé des dossiers de devoirs, intégré en prérequis dans `tests/run-all.sh` et dans GitHub Actions.
- Support de l'exécution modulaire ciblée par arguments dans `tests/run-all.sh` (ex. `bash run-all.sh 1-Intro-OT 8-Calage`) et détection robuste du répertoire racine du dépôt.
- Mécanisme de réessai automatique (retry) dans `tests/find-ipynb-files.py` en cas de collision éphémère de ports TCP ZeroMQ.
- Sauvegarde systématique des artefacts de test (`test-durations.csv`) sur CircleCI (`when: always`) et GitHub Actions (`if: always()`).
- Fichier de configuration `.coderabbit.yaml` pour la revue de code automatique sur les Pull Requests.

### Modifié
- Normalisation des noms de fichiers : renommage sans espaces blancs de l'aide-mémoire (`0-Deroulement/OpenTURNS_cheat_sheet.md` et `.pdf`).
- Factorisation du banc de tests : création du module partagé `tests/test_utils.py` regroupant la découverte des fichiers, l'orchestration multi-processus, la gestion des arguments et l'export CSV des durées, éliminant la duplication entre `find-ipynb-files.py` et `find-py-files.py`.
- Chapitre 6 (Krigeage) : utilisation des classes de processus gaussiens graduées dans le module principal `ot` (`ot.GaussianProcessFitter`, `ot.GaussianProcessRegression`, `ot.GaussianProcessConditionalCovariance`, `ot.ConditionedGaussianProcess`).
- Chapitres 4 et 5 : appel de `.getResult().getMetaModel()` sur `ot.LinearLeastSquares`.
- Chapitre 9 (Fiabilité) : configuration du point initial directement sur le solveur (`solver.setStartingPoint(...)`) pour FORM et SORM.
- Chapitre 2 (Quantification) : utilisation d'`ot.Interval` pour spécifier les bornes de `ot.TruncatedDistribution` et inversion des arguments de `setKnownParameter`.
- Chapitre 3 (Propagation) : retour d'une séquence 2D native Python (`list`) pour le gradient et affichage avec `ot.Matrix` sans dépendance envers NumPy.
- Chapitre 8 (Calage) : utilisation du solveur `ot.NLopt("LD_LBFGS")` pour garantir la convergence sur le modèle de Chaboche.
- Optimisation majeure de l'étape d'installation CircleCI : utilisation de `cimg/python:3.11`, suppression du téléchargement de Miniforge, élimination de la compilation C++ de NumPy et mise en cache pip (installation réduite de 5 min à moins de 30 s).
- Bridage du parallélisme à `N_JOBS=2` sur CircleCI pour respecter les quotas stricts du conteneur Docker Medium (2 CPU, 4 Go RAM) et éliminer les plantages par dépassement de mémoire (OOM).
- Factorisation du modèle de poutre encastrée : utilisation de `openturns.usecases.cantilever_beam.CantileverBeam` dans les chapitres aval (`5-Chaos`, `6-krigeage`, `9-Fiabilite`, `4-Sensibilite/Stack`), éliminant la duplication de `class Plongeoir` et des instanciations manuelles.
- Factorisation du modèle de crue de rivière : utilisation de `openturns.usecases.flood_model.FloodModel` dans les exercices d'analyse de sensibilité (`4-Sensibilite`), éliminant la duplication de `functionCrue8vars` et des lois marginales ($Q, K_s, Z_v, Z_m$).
- `README.md` : documentation de `tests/run-all.sh`, formalisation de la doctrine de factorisation des modèles de référence (poutre encastrée et modèle de crue via `openturns.usecases`), suppression des versions dupliquées, ajout du badge GitHub Actions, référence à `setup-conda.sh` et licence LGPL v3.

### Corrigé
- Gestion de l'absence du module `otguibase` dans `7-SALOME-OT/Cantilever-Beam/cantileverBeam-symbolic.py` lors de l'exécution du banc de tests hors de la plateforme graphique SALOME-Hydro.

### Supprimé
- Retrait des répertoires `Solutions/` (37 fichiers) pour la distribution de la version élève sans corrigés.
- Suppression du fichier redondant `requirements.yml` au profit exclusif de `requirements.txt`.
- Désactivation de l'export automatique du fichier PDF dans `5-Chaos/convergence-chaos-integration.ipynb` pour garder l'arbre Git propre.

## [1.26] - 2026-12-26

Année universitaire 2025-2026, basée sur OpenTURNS 1.26.

### Ajouté
- **Calage non linéaire (Thème 8) :** Nouveaux exercices et devoirs de calage déterministe et bayésien sur le modèle de Chaboche, complétés par l'analyse de sensibilité à l'écrouissage $\gamma$ et le tracé des lois a posteriori.
- **Processus gaussiens et krigeage (Thème 6) :** Nouveaux carnets d'interpolation spatiale 2D de données de stations météorologiques, démonstrations de krigeage 1D séquentiel et optimisation EGO.
- **Calcul parallèle (Thème 1) :** Ajout du script autonome `Fonctions-Solution_multiprocessing.py` démontrant l'accélération d'une `PythonFunction` par parallélisation multi-cœurs (`n_cpus`).
- **Validation du chaos polynomial (Thème 5) :** Exercices de validation croisée analytique (LOO) et vérification de l'orthogonalité des polynômes de la base.
- **Modèle de référence centralisé :** Création de `0-Deroulement/Poutre-encastree.md` factorisant la géométrie et les propriétés mécaniques du cas d'étude utilisé à travers tous les chapitres.
- **Infrastructure CI et métriques :** Intégration du workflow GitHub Actions, parallélisation multi-processus de la suite de tests (`run-all.sh`), et script de classement des durées d'exécution (`tests/print-durations.py`).

### Modifié
- **Migration vers OpenTURNS 1.26 :** Actualisation de `requirements.txt` (`openturns==1.26`) et suppression de Spyder des prérequis obligatoires.
- **Refonte de l'API de krigeage :** Remplacement de `KrigingAlgorithm` par la nouvelle API `GaussianProcessFitter` et `GaussianProcessRegression`.
- **Méthodes du chaos polynomial :** Remplacement de la méthode obsolète `getStrataCumulatedCardinal` par `getBasisSizeFromTotalDegree`.
- **Homogénéisation physique :** Remplacement du caoutchouc par la fibre de verre dans le modèle de poutre console et uniformisation des unités physiques ($E$ en Pa, $F$ en N, $L$ en m, $I$ en $\text{m}^4$).
- **Optimisation de l'intégration continue :** Remplacement de l'installation de Miniforge par l'image `cimg/python:3.11` et mise en cache pip sous CircleCI (étape d'installation réduite de 5 min à moins de 30 s).

### Corrigé
- **Incompatibilité `otbenchmark` :** Résolution du crash sur `ot.LHS` via le bornage `numpy<2` et `otbenchmark>=0.2.1`.
- **Évaluation du krigeage :** Correction de l'évaluation du score de validation prédictive $Q^2$ et de la copule dans `Exercice-Krigeage.ipynb`.
- **Résilience et OOM en CI :** Bridage à 2 ouvriers (`N_JOBS=2`) pour respecter la mémoire du conteneur CircleCI Medium, et tolérance aux collisions de ports ZeroMQ au démarrage des noyaux.
- **Propagation des incertitudes :** Correction de la valeur numérique du facteur d'importance de la longueur $L$ et clarification du rôle des matrices de Pearson et Spearman dans `Exercice-Tendance-centrale-cantilever-beam.ipynb`.

## [1.24] - 2025-02-25

Année universitaire 2024-2025, basée sur OpenTURNS 1.24.

### Ajouté
- **Calage déterministe et bayésien (Thème 8) :** Création des carnets `Exercice-calage-deterministe-Chaboche.ipynb` (moindres carrés linéaires, analyse de la fonction coût) et `Exercice-calage-bayesien-Chaboche.ipynb` (calage gaussien non linéaire et tracé des lois a posteriori).
- **Organisation des devoirs :** Création de sous-dossiers dédiés `Devoirs/` dans `1-Intro-OT` et `2-Quantification`, incluant le sujet d'examen `Hebey-2022-2023-Exercice-1-sujet.ipynb`.
- **Analyse d'incertitudes sur la poutre console :** Calcul de l'espérance du développement de Taylor d'ordre 2 (`3-Propagation`) et explicitation des estimateurs de Sobol (Saltelli et Martinez) face aux indices SRC (`4-Sensibilite`).
- **Formatage tabulaire :** Intégration de la bibliothèque `tabulate` dans `requirements.txt` pour le rendu propre des tableaux de synthèse dans les carnets.

### Modifié
- **Migration vers OpenTURNS 1.24 :** Mise à niveau globale de l'ensemble des carnets et scripts du cours.
- **Évolution de l'API des distributions :** Remplacement systématique de `ComposedDistribution` par `JointDistribution` (`1-Intro-OT` et `2-Quantification`).
- **Évolution de l'API du chaos polynomial :** Remplacement de `getStrataCumulatedCardinal` par `getBasisSizeFromTotalDegree`.
- **Disposition graphique :** Utilisation de `createGridFromGraphList` pour la génération des grilles de figures comparatives.
- **Normalisation du code :** Formatage de l'ensemble des scripts Python avec l'outil `black`.

### Corrigé
- **Distinction tolérance / confiance :** Correction de la formulation statistique entre intervalle de tolérance et intervalle de confiance dans l'analyse de tendance centrale (`3-Propagation`).
- **Modèle probabiliste de la poutre :** Correction de la description mathématique de la loi uniforme de la longueur $L$ pour concorder rigoureusement avec le code numérique.

### Supprimé
- Retrait des carnets `plot-kolmogorov-pvalue.ipynb` et `plot-kolmogorov-statistics.ipynb` qui dupliquaient les exemples de la documentation officielle d'OpenTURNS.

## [1.21] - 2024-01-24

Année universitaire 2023-2024, basée sur OpenTURNS 1.21.

### Ajouté
- **Chaos polynomial par intégration et moindres carrés (Thème 5) :** Ajout de `Exercice-chaos-cantilever-beam-Integration.ipynb` (PCE calculé par quadrature) et de `Exercice-chaos-ishigami-LeastSquares.ipynb` (PCE par régression sur la fonction non linéaire Ishigami).
- **Méthodologie globale d'étude des incertitudes :** Intégration du schéma de référence de la méthodologie ABC dans la page d'accueil (`0-Deroulement/Presentation.md`), avec mise en évidence de l'étape C' d'analyse de sensibilité.
- **Harmonisation des notations :** Refonte de `0-Deroulement/Notations.md` fixant les conventions mathématiques rigoureuses du cours (majuscules pour les variables aléatoires, minuscules pour les réalisations, etc.).
- **Partenaires industriels :** Actualisation des logos institutionnels du consortium OpenTURNS (EDF R&D, Airbus, Phimeca, ONERA, IMACS).

### Modifié
- **Migration vers OpenTURNS 1.21 :** Mise à niveau de l'ensemble des carnets du cours pour la version 1.21.
- **API graphique et palettes :** Adaptation des tracés aux nouvelles fonctions de gestion des couleurs (`Drawable.BuildDefaultPalette` et `BuildPalette`).
- **Analyse de corrélation :** Mise à jour des calculs de corrélation linéaire et de rang avec la classe `CorrelationAnalysis`.
- **Manipulation des échantillons :** Actualisation des méthodes d'affichage et de conversion pour les classes `Point` et `Sample`.

### Corrigé
- **Krigeage et processus gaussiens :** Correction des modèles de covariance et des paramètres d'optimisation dans les exercices du Thème 6.
- **Table des matières et liens :** Correction des liens hypertextes et de la table des matières dans `Theme-3-propagation.md`.
- **Pipeline CI CircleCI :** Correction de la procédure d'installation pip pour stabiliser l'environnement d'exécution des tests sous Linux.

## [1.19] - 2023-03-04

Année universitaire 2022-2023, basée sur OpenTURNS 1.19.

### Ajouté
- **Guides méthodologiques (Thèmes 5 & 6) :** Rédaction complète du guide de krigeage (`guide-krigeage.md`) et du guide du chaos polynomial (`guide-chaos-polynomial.md`) explicitant les fondements mathématiques, les types de noyaux de covariance et le choix des bases orthogonales.
- **Sensibilité aux hyperparamètres de krigeage :** Ajout de `Demo-krigeage-1D-mauvais-theta.ipynb` illustrant l'impact d'une mauvaise longueur de corrélation $\theta$ sur l'intervalle de confiance et l'interpolation.
- **Lignes de niveau 2D :** Ajout de `1-Intro-OT/Extra/contour_plot_with_OpenTURNS.ipynb` pour l'apprentissage du tracé de contours 2D avec `ot.Contour`.
- **Estimation non paramétrique (Thème 2) :** Enrichissement des exercices d'estimation par noyau de densité avec les données du geyser *Old Faithful* et personnalisation des histogrammes sans bords.
- **Suivi de calcul :** Intégration du module `tqdm` dans `requirements.txt` pour le suivi des boucles d'évaluation intensives.

### Modifié
- **Migration vers OpenTURNS 1.19 :** Mise à niveau globale de `requirements.txt` et adaptation des notebooks du cours.
- **Remplacement de la classe dépréciée `Rot` :** Abandon de l'ancienne classe de rotation au profit des fonctions natives d'algèbre géométrique.
- **Documentation du code :** Ajout systématique de docstrings conformes PEP 257 dans les fonctions Python avec spécification des types d'entrée/sortie.
- **Priorité aux classes natives OpenTURNS :** Remplacement des structures NumPy par `ot.Point` et `ot.Sample` dans les démonstrations d'introduction.

### Corrigé
- **Gestion des équations LaTeX :** Reformatage des expressions mathématiques dans les guides Markdown pour un rendu fidèle sur GitHub.
- **Insertion des médias :** Correction des chemins d'accès relatifs des images et logos partenaires dans les présentations des Thèmes 1 et 2.
- **Pipeline CI CircleCI :** Migration de l'environnement virtuel vers Miniforge sous Docker pour stabiliser la résolution des paquets Conda.

## [1.17] - 2022-02-16

Année universitaire 2021-2022, basée sur OpenTURNS 1.17.

### Ajouté
- **Aide-mémoire OpenTURNS :** Création complète de l'aide-mémoire synthétique (`0-Deroulement/OpenTURNS cheat sheet.md`) résumant la syntaxe des distributions, des simulations de Monte-Carlo, de l'analyse de sensibilité et de la métamodélisation.
- **Optimisation globale EGO (Thème 6) :** Ajout des carnets `Demo-Optimiser-avec-EGO.ipynb` et `Demo-open-EGO.ipynb` détaillant le critère d'amélioration espérée (*Expected Improvement*) et le compromis exploration/exploitation.
- **Indices SRC avec bootstrap (Thème 4) :** Ajout des exercices `Exercice-SRC-with-bootstrap.ipynb` et `Exercice-SRC-with-linear-regression.ipynb` pour l'estimation des intervalles de confiance des indices de sensibilité par moindres carrés linéaires.
- **Quadrature de Gauss tensorisée (Thème 5) :** Ajout de `tensorized-gauss-quadrature.ipynb` pour l'intégration numérique multidimensionnelle appliquée au calcul des coefficients du chaos.
- **Fiabilité structurale (Thème 9) :** Ajout de `Exercice-FORM-SORM-cantilever-beam.ipynb` pour l'estimation des probabilités de défaillance rare et des facteurs d'importance Hasofer-Lind.

### Modifié
- **Migration vers OpenTURNS 1.17 :** Mise à niveau de `requirements.txt` vers OpenTURNS 1.17.
- **API graphique :** Remplacement de `VisualTest.DrawPairs` par `VisualTest_DrawPairs` pour les nuages de paires multivariés.
- **Simulation du chaos :** Utilisation de `FunctionalChaosRandomVector` pour l'échantillonnage direct à partir des coefficients du métamodèle.
- **Statistiques descriptives :** Actualisation des appels `computeStandardDeviation` selon les nouvelles spécifications d'OpenTURNS 1.17.

### Corrigé
- **Optimisation CircleCI :** Suppression de la dépendance lourde `pandas` pour accélérer significativement l'installation des conteneurs de test.
- **Stabilité de l'évaluation :** Augmentation du délai d'expiration (timeout) de `nbconvert` pour éviter les arrêts prématurés sur les simulations de Monte-Carlo exigeantes.
- **Formulation mathématique :** Correction de l'intervalle de confiance de la moyenne dans l'exercice d'estimation en tendance centrale (`3-Propagation`).

## [1.16] - 2021-02-17

Année universitaire 2020-2021, basée sur OpenTURNS 1.16. Version initiale structurée du cours.

### Ajouté
- **Architecture pédagogique (Thèmes 1 à 9) :** Création de l'ensemble des cours magistraux et travaux pratiques articulés autour des étapes de traitement des incertitudes :
  - **Thème 1 (Introduction) :** Manipulation des classes fondamentales `Point`, `Sample`, vecteurs aléatoires, distributions de probabilité et fonctions Python.
  - **Thème 2 (Quantification) :** Ajustement paramétrique 1D par maximum de vraisemblance, estimation de densité non paramétrique par noyau et tests d'adéquation de Kolmogorov-Smirnov.
  - **Thème 3 (Propagation) :** Estimation en tendance centrale, simulations de Monte-Carlo et approximations de Taylor (méthode delta linéaire et quadratique).
  - **Thème 4 (Sensibilité) :** Analyse de sensibilité globale par indices de Sobol (Saltelli, Martinez) et coefficients de régression standardisés (SRC).
  - **Thème 5 (Chaos polynomial) :** Décomposition sur bases de polynômes orthogonaux univariés et multivariés, et estimation des coefficients par moindres carrés.
  - **Thème 6 (Krigeage) :** Métamodélisation par processus gaussiens, choix des noyaux de covariance et optimisation des longueurs de corrélation.
  - **Thème 7 (SALOME-OT) :** Étude de cas industriels couplés avec la plateforme SALOME.
  - **Thème 8 (Calage) :** Introduction au calage déterministe de paramètres par moindres carrés non linéaires.
  - **Thème 9 (Fiabilité) :** Évaluation des probabilités de défaillance rare par les méthodes FORM et SORM sur le modèle de poutre console.
- **Intégration continue CircleCI :** Mise en place du premier banc de test automatisé exécutant l'ensemble des carnets Jupyter via `jupyter nbconvert`.
- **Gestion des dépendances :** Création du fichier `requirements.txt` ciblant OpenTURNS 1.16, `numpy`, `scipy`, `matplotlib` et `otbenchmark`.

[Non publié]: https://github.com/mbaudin47/otsupgalilee-eleve/compare/1.26...HEAD
[1.26]: https://github.com/mbaudin47/otsupgalilee-eleve/compare/1.24...1.26
[1.24]: https://github.com/mbaudin47/otsupgalilee-eleve/compare/1.21...1.24
[1.21]: https://github.com/mbaudin47/otsupgalilee-eleve/compare/1.19...1.21
[1.19]: https://github.com/mbaudin47/otsupgalilee-eleve/compare/1.17...1.19
[1.17]: https://github.com/mbaudin47/otsupgalilee-eleve/compare/1.16...1.17
[1.16]: https://github.com/mbaudin47/otsupgalilee-eleve/releases/tag/1.16
