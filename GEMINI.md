# Directives Gemini CLI pour le projet otsupgalilee-eleve (Dépôt Étudiant Public)

Ce document définit les consignes architecturales, méthodologiques et de sécurité spécifiques au dépôt public étudiant **otsupgalilee-eleve**.

---

## 1. Interdiction absolue des dossiers de solutions

* **Règle fondamentale :**
  Ce dépôt est public et destiné aux étudiants de SupGalilée. **Aucun dossier `Solutions/` ni `Devoirs_Solutions/` ne doit être commis ou poussé sur ce dépôt.**
* **Procédure de nettoyage obligatoire :**
  Avant toute validation (`commit`), exécuter systématiquement le script de nettoyage pour garantir qu'aucune solution n'est présente dans l'arbre de travail :
  ```bash
  bash tests/cleanup.sh
  ```

---

## 2. Environnements Python et politique de versions OpenTURNS

* **Vérification préalable obligatoire :**
  Avant toute exécution de script ou de carnet interactif, vérifier explicitement l'environnement actif :
  ```bash
  which python
  python -c "import openturns as ot; print(ot.__version__)"
  ```
* **Règles d'affectation des environnements :**
  - **`supgalilee2627`** (Python 3.12 / OpenTURNS 1.28) : Cible par défaut pour l'année universitaire 2026-2027.
  - **`supgalilee2526`** (Python 3.11 / OpenTURNS 1.26) : Rétrocompatibilité avec la promotion 2025-2026.
  - **`ot127`** (OpenTURNS 1.27) : Tests croisés de non-régression.
* **Exécution chirurgicale :**
  Valider chaque carnet modifié individuellement avant tout lancement de test plus large.

---

## 3. Conventions de nommage

* **Aucun espace blanc** dans les noms de fichiers ou de dossiers.
* Utiliser le tiret `-` pour les énoncés d'exercices : `Exercice-<sujet>.ipynb` ou `Devoir-<sujet>.ipynb`.
* Contrôle automatique de conformité :
  ```bash
  python tests/check-naming-conventions.py
  ```

---

## 4. Encadrement du flux Git et de GitHub CLI (`gh`)

* **Lecture seule autorisée sans confirmation :**
  Consultation des tickets, PRs, diffs et états de CI (`gh issue list`, `gh pr list`, `gh pr diff`).
* **Validation humaine préalable obligatoire :**
  Toute opération d'écriture (`git commit`, `git push`, création de branche, `gh pr create`) nécessite une directive explicite et validée de l'utilisateur.

---

## 5. Bonnes pratiques de code OpenTURNS

* Privilégier les structures natives d'OpenTURNS (`ot.Sample`, `ot.Point`, `ot.Indices`, `ot.Matrix`) plutôt que les tableaux NumPy `np.array()`.
* Utiliser la terminologie scientifique française rigoureuse : "bibliothèque", "loi de probabilité", "échantillon".
