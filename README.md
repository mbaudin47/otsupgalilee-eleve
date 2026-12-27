[![CircleCI](https://circleci.com/gh/mbaudin47/otsupgalilee-eleve.svg?style=svg)](https://circleci.com/gh/mbaudin47/otsupgalilee-eleve)
[![CI](https://github.com/mbaudin47/otsupgalilee-eleve/actions/workflows/ci.yml/badge.svg)](https://github.com/mbaudin47/otsupgalilee-eleve/actions/workflows/ci.yml)

![Logo Sup Galilée](0-Deroulement/assemblage_logos.png)

# otsupgalilee-eleve
Cette page présente le matériel pédagogique à destination des élèves pour des cours OpenTURNS à SupGalilée (Université Paris XIII), dans l'option Mathématiques Appliquées et Calcul Scientifique (MACS). L'objectif pédagogique de ce cours est de compléter la formation des élèves sur le traitement des incertitudes par une formation qui mêle la théorie et la pratique en langage Python avec la bibliothèque OpenTURNS.
Nous fournissons des rappels de cours ainsi que des présentations thématiques accompagnés d'exercices corrigés. Plusieurs devoirs sont fournis pour chaque thème. 

**Contact** : Michaël Baudin, michael.baudin.supgalilee@gmail.com

## Principes
Les principes généraux de la formation sont les suivants.
* Travaux pratiques OpenTURNS : 12 séances de 3h de janvier à février
* Évaluation : Travail, éventuellement en groupe, sur un projet.

La liste suivante présente un exemple de déroulement possible :
* Séance 1 : introduction à la méthodologie ABC, à OpenTURNS
* Séance 2 : introduction à OpenTURNS, suite et fin
* Séance 3 : quantification des incertitudes - étape B
* Séance 4 : propagation des incertitudes - étape C
* Séance 5 : analyse de sensibilité globale - étape C'
* Séance 6 : créer des méta-modèles de chaos
* Séance 7 : créer des méta-modèles de krigeage
* Séance 8 : calage par des méthodes bayésiennes et non bayésiennes
* Séance 9 : calage par des méthodes bayésiennes et non bayésiennes - suite
* Séance 10 : introduction à SALOME et son interface graphique d'OpenTURNS

## Table des matières
Documents transversaux :
- [Présentation générale](https://github.com/mbaudin47/otsupgalilee-eleve/blob/master/0-Deroulement/Presentation.md)
- [Aide-mémoire OpenTURNS](0-Deroulement/OpenTURNS_cheat_sheet.md)
- [Table des notations mathématiques](https://github.com/mbaudin47/otsupgalilee-eleve/blob/master/0-Deroulement/Notations.md)

Thèmes abordés :
- [Thème 1 : Introduction à OpenTURNS](https://github.com/mbaudin47/otsupgalilee-eleve/blob/master/1-Intro-OT/Theme-1-introduction-OpenTURNS.md)
- [Thème 2 : Quantification des incertitudes](https://github.com/mbaudin47/otsupgalilee-eleve/blob/master/2-Quantification/Theme-2-quantification.md)
- [Thème 3 : Propagation des incertitudes](https://github.com/mbaudin47/otsupgalilee-eleve/blob/master/3-Propagation/Theme-3-propagation.md)
- [Thème 4 : Analyse de sensibilité](https://github.com/mbaudin47/otsupgalilee-eleve/blob/master/4-Sensibilite/Theme-4-sensibilite.md)
- [Thème 5 : Chaos polynomial](https://github.com/mbaudin47/otsupgalilee-eleve/blob/master/5-Chaos/Theme-5-chaos.md)
- [Thème 6 : Krigeage](https://github.com/mbaudin47/otsupgalilee-eleve/blob/master/6-krigeage/Theme-6-krigeage.md)
- [Thème 7 : SALOME et OpenTURNS](https://github.com/mbaudin47/otsupgalilee-eleve/blob/master/7-SALOME-OT/Theme-7-salome-ot.md)
- [Thème 8 : Calage](https://github.com/mbaudin47/otsupgalilee-eleve/blob/master/8-Calage/Theme-8-Calage.md)
- [Thème 9 : Fiabilité](https://github.com/mbaudin47/otsupgalilee-eleve/blob/master/9-Fiabilite/Exercice-FORM-SORM-cantilever-beam.ipynb)

## Modèles de référence et doctrine de factorisation

Le cours illustre les méthodes d'analyse d'incertitudes principalement sur le modèle mécanique et probabiliste de la **poutre encastrée** (ou *plongeoir*), décrit en détail dans le document de référence [0-Deroulement/Poutre-encastree.md](0-Deroulement/Poutre-encastree.md), ainsi que sur le **modèle de crue de rivière** (*flood model*).

### Compromis entre autonomie pédagogique et factorisation de code
Pour concilier l'autonomie de chaque carnet Jupyter (pouvant être téléchargé et exécuté isolément) et la réduction de la duplication de code :

1. **Apprentissage de la modélisation objet (Thèmes 3 et 4) :**  
   La définition de la poutre encastrée sous la forme d'une classe Python structurée (`class Plongeoir` ou `class CantileverBeam`) est maintenue explicitement dans les premiers exercices. Cet objectif pédagogique enseigne aux étudiants comment encapsuler un modèle physique (`SymbolicFunction` ou `PythonFunction`) et un modèle probabiliste (`JointDistribution`) au sein d'une classe réutilisable.

2. **Factorisation via les cas d'étude natifs d'OpenTURNS (Thèmes 5 à 9) :**  
   Afin de ne pas introduire de bibliothèque locale personnalisée (qui briserait l'exécution autonome des carnets hors de l'arborescence du dépôt), les carnets avancés (Chaos polynomial, Krigeage, Calage, Fiabilité) s'appuient directement sur les cas d'étude officiels intégrés nativement à OpenTURNS :
   * **Poutre encastrée ([Cantilever beam](https://openturns.github.io/openturns/latest/usecases/use_case_cantilever_beam.html)) :**
     ```python
     from openturns.usecases import cantilever_beam

     cb = cantilever_beam.CantileverBeam()
     model = cb.model
     # Attention : utiliser independentDistribution lorsque les entrées sont indépendantes
     distribution = cb.independentDistribution
     ```
   * **Modèle de crue ([Flood model](https://openturns.github.io/openturns/latest/usecases/use_case_flood_model.html)) :**
     ```python
     from openturns.usecases import flood_model

     fm = flood_model.FloodModel()
     model = fm.model
     distribution = fm.distribution
     ```

## Installation du contenu pédagogique
Pour récupérer le contenu de la formation :
```bash
git clone https://github.com/mbaudin47/otsupgalilee-eleve.git
cd otsupgalilee-eleve
```

## Installation de l'environnement Python

Les dépendances et versions requises sont spécifiées dans le fichier [requirements.txt](requirements.txt). Pour des instructions détaillées d'installation d'OpenTURNS, vous pouvez vous référer à la [documentation officielle d'OpenTURNS](https://openturns.github.io/openturns/latest/install.html).

### Option 1 : Création automatique d'un environnement Conda (recommandé)
Le script `setup-conda.sh` permet de créer et configurer l'environnement `venvOTSupGalilee` :
```bash
bash setup-conda.sh
conda activate venvOTSupGalilee
```

### Option 2 : Installation dans un environnement existant
Avec Conda ou Mamba :
```bash
conda install --file requirements.txt
```
ou avec `pip` :
```bash
pip install -r requirements.txt
```

### Lancement des travaux pratiques
Une fois l'environnement activé :
```bash
jupyter lab
```

## Exécution des tests unitaires

Le dépôt contient une suite de tests automatisés validant l'ensemble des 84 notebooks élèves et des scripts Python.

Pour exécuter tous les tests :
```bash
cd tests
bash run-all.sh
```

### Caractéristiques de la suite de tests :
* **Exécution parallèle :** Les tests s'exécutent automatiquement en parallèle sur tous les cœurs CPU disponibles (`ProcessPoolExecutor`).
* **Non-arrêt sur échec :** L'évaluation se poursuit jusqu'au bout et récapitule la liste des échecs à la fin.
* **Tableau des durées :** Un bilan trié affiche les 20 scripts les plus lents afin de repérer les goulets d'étranglement.

Pour tester manuellement un dossier ou limiter le nombre de processus :
```bash
# Exemple sur le chapitre 8 avec 4 processus en parallèle :
python tests/find-ipynb-files.py 8-Calage 100 -j 4
```

## Historique des versions
L'historique complet des évolutions par promotion et version d'OpenTURNS est consigné dans le fichier [CHANGELOG.md](CHANGELOG.md).

## Licence
Ce projet est distribué sous licence GNU Lesser General Public License v3.0 (voir le fichier [LICENSE](LICENSE)).
