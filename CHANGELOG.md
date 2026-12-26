# Journal des modifications (Changelog)

Toutes les modifications notables apportées à ce projet sont documentées dans ce fichier.

Le format est basé sur [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/).
Les numéros de version correspondent aux versions de la bibliothèque **OpenTURNS** utilisées lors de chaque année universitaire à SupGalilée (Université Sorbonne Paris Nord, option Mathématiques Appliquées et Calcul Scientifique).

## [Non publié] - 2026-2027

Préparation de l'année universitaire 2026-2027, basée sur OpenTURNS 1.28.

### Ajouté
- Migration vers **OpenTURNS 1.28** (environnement local `supgalilee2627` sous Python 3.12).
- Workflow GitHub Actions (`.github/workflows/ci.yml`) pour l'intégration continue.
- Parallélisation multi-processus de la suite de tests unitaires via `ProcessPoolExecutor` (avec support de l'option `-j / --jobs`).
- Détection dynamique du nombre total de cœurs disponibles sur la machine locale via `nproc`.
- Script de mesure et de classement des temps d'exécution des tests (`tests/print-durations.py`).
- Mécanisme de réessai automatique (retry) dans `tests/find-ipynb-files.py` en cas de collision éphémère de ports TCP ZeroMQ.
- Sauvegarde systématique des artefacts de test (`test-durations.csv`) sur CircleCI (`when: always`) et GitHub Actions (`if: always()`).
- Fichier de configuration `.coderabbit.yaml` pour la revue de code automatique sur les Pull Requests.

### Modifié
- Chapitre 6 (Krigeage) : utilisation des classes de processus gaussiens graduées dans le module principal `ot` (`ot.GaussianProcessFitter`, `ot.GaussianProcessRegression`, `ot.GaussianProcessConditionalCovariance`, `ot.ConditionedGaussianProcess`).
- Chapitres 4 et 5 : appel de `.getResult().getMetaModel()` sur `ot.LinearLeastSquares`.
- Chapitre 9 (Fiabilité) : configuration du point initial directement sur le solveur (`solver.setStartingPoint(...)`) pour FORM et SORM.
- Chapitre 2 (Quantification) : utilisation d'`ot.Interval` pour spécifier les bornes de `ot.TruncatedDistribution` et inversion des arguments de `setKnownParameter`.
- Chapitre 3 (Propagation) : retour d'une séquence 2D native Python (`list`) pour le gradient et affichage avec `ot.Matrix` sans dépendance envers NumPy.
- Chapitre 8 (Calage) : utilisation du solveur `ot.NLopt("LD_LBFGS")` pour garantir la convergence sur le modèle de Chaboche.
- Optimisation majeure de l'étape d'installation CircleCI : utilisation de `cimg/python:3.11`, suppression du téléchargement de Miniforge, élimination de la compilation C++ de NumPy et mise en cache pip (installation réduite de 5 min à moins de 30 s).
- Bridage du parallélisme à `N_JOBS=2` sur CircleCI pour respecter les quotas stricts du conteneur Docker Medium (2 CPU, 4 Go RAM) et éliminer les plantages par dépassement de mémoire (OOM).
- `README.md` : documentation de `tests/run-all.sh`, suppression des versions dupliquées, ajout du badge GitHub Actions, référence à `setup-conda.sh` et licence LGPL v3.

### Supprimé
- Retrait des répertoires `Solutions/` (37 fichiers) pour la distribution de la version élève sans corrigés.
- Suppression du fichier redondant `requirements.yml` au profit exclusif de `requirements.txt`.
- Désactivation de l'export automatique du fichier PDF dans `5-Chaos/convergence-chaos-integration.ipynb` pour garder l'arbre Git propre.

## [1.26] - 2026-12-26

Année universitaire 2025-2026, basée sur OpenTURNS 1.26.

### Ajouté
- Nouveaux exercices et devoirs de calage non linéaire de Chaboche (`8-Calage`).
- Nouveaux carnets de démonstration de krigeage séquentiel et processus gaussiens (`6-krigeage`).
- Exercices sur les estimateurs de Sobol et SRC par régression linéaire (`4-Sensibilite`).

### Modifié
- Mise à niveau de `requirements.txt` vers OpenTURNS 1.26.
- Adaptation des modèles au nouveau module de processus gaussiens.

## [1.24] - 2025-02-25

Année universitaire 2024-2025, basée sur OpenTURNS 1.24.

### Ajouté
- Exercices et devoirs de calage bayésien et déterministe avec `NonLinearLeastSquaresCalibration`.
- Analyse de variance et décomposition polynomiale du chaos sur le cas de la poutre console.
- Devoirs sur la copule gaussienne et la convolution de densités (`2-Quantification`).

### Modifié
- Actualisation de l'ensemble des carnets pour OpenTURNS 1.24.

## [1.21] - 2024-01-24

Année universitaire 2023-2024, basée sur OpenTURNS 1.21.

### Ajouté
- Table des matières globale et organisation thématique du cours (Thèmes 1 à 9).
- Exemples et exercices de krigeage 2D spatiaux issus de cas d'ingénierie (StackOverflow).
- Devoirs d'analyse de sensibilité sur la poutre en traction axiale.

### Modifié
- Support d'OpenTURNS 1.21.

## [1.19] - 2023-03-04

Année universitaire 2022-2023, basée sur OpenTURNS 1.19.

### Ajouté
- Rédaction du guide de krigeage et du guide du chaos polynomial.
- Exercices de troncature de distributions et intégration de Gauss-Kronrod.
- Démonstration de l'algorithme d'optimisation globale EGO (*Efficient Global Optimization*).

### Modifié
- Support d'OpenTURNS 1.19.

## [1.17] - 2022-02-16

Année universitaire 2021-2022, basée sur OpenTURNS 1.17.

### Ajouté
- Exercices de fiabilité FORM et SORM sur le modèle de poutre console.
- Exercices de décomposition de Taylor et calculs de gradients.
- Intégration de la validation de métamodèles multidimensionnels.

### Modifié
- Mise à niveau de `requirements.txt` vers OpenTURNS 1.17.

## [1.16] - 2021-02-17

Année universitaire 2020-2021, basée sur OpenTURNS 1.16.

### Ajouté
- Structuration initiale des thèmes pédagogiques (Thèmes 1 à 7).
- Carnets fondamentaux d'introduction : `Point`, `Sample`, `RandomVector`, `Distribution`.
- Mise en place de l'intégration continue CircleCI avec `nbconvert`.

[Non publié]: https://github.com/mbaudin47/otsupgalilee-eleve/compare/1.26...HEAD
[1.26]: https://github.com/mbaudin47/otsupgalilee-eleve/compare/1.24...1.26
[1.24]: https://github.com/mbaudin47/otsupgalilee-eleve/compare/1.21...1.24
[1.21]: https://github.com/mbaudin47/otsupgalilee-eleve/compare/1.19...1.21
[1.19]: https://github.com/mbaudin47/otsupgalilee-eleve/compare/1.17...1.19
[1.17]: https://github.com/mbaudin47/otsupgalilee-eleve/compare/1.16...1.17
[1.16]: https://github.com/mbaudin47/otsupgalilee-eleve/releases/tag/1.16
