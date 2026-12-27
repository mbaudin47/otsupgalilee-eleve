# -*- coding: utf-8 -*-
"""
Vérificateur des conventions de nommage des répertoires et fichiers du projet otsupgalilee-eleve.

Règles vérifiées :
1. Aucun espace blanc dans les noms de répertoires ou de fichiers.
2. Suffixe standardisé au singulier avec majuscule pour les solutions : '-Solution.ipynb'
   (interdiction formelle de '-Solutions.ipynb' ou '-solution.ipynb').
3. Répertoire de devoirs unifié : 'Devoirs' ou 'Devoirs_Solutions' (interdiction de 'Solutions_Devoirs').
4. Respect de la nomenclature des chapitres à la racine : '<N>-<Nom>' ou répertoires autorisés.

Examples
--------
$ python tests/check-naming-conventions.py [root_directory]
"""

import os
import re
import sys

EXCLUDED_DIRS = {".git", ".ipynb_checkpoints", "__pycache__", "venvOTSupGalilee"}
ALLOWED_ROOT_DIRS = {
    ".circleci",
    ".git",
    ".github",
    "Bibliography_OpenTURNS",
    "docs",
    "notebook",
    "tests",
}
CHAPTER_DIR_PATTERN = re.compile(r"^[0-9]+-[A-Za-z0-9_-]+$")


def check_naming_conventions(root_dir="."):
    """
    Parcourt l'arborescence et vérifie la conformité avec les conventions du projet.
    Retourne la liste des erreurs détectées.
    """
    errors = []

    # 1. Vérification des répertoires à la racine
    try:
        root_entries = os.listdir(root_dir)
    except OSError as e:
        return [f"Impossible de lire le répertoire racine '{root_dir}': {e}"]

    for entry in sorted(root_entries):
        full_path = os.path.join(root_dir, entry)
        if os.path.isdir(full_path):
            if entry in EXCLUDED_DIRS or entry in ALLOWED_ROOT_DIRS:
                continue
            if not CHAPTER_DIR_PATTERN.match(entry):
                errors.append(
                    f"[Répertoire racine non conforme] '{entry}' ne respecte pas le format '<N>-<Thème>'"
                )

    # 2. Parcours récursif de l'ensemble du dépôt
    for dirpath, dirnames, filenames in os.walk(root_dir):
        # Filtrer les répertoires exclus
        dirnames[:] = [
            d
            for d in dirnames
            if d not in EXCLUDED_DIRS and not d.startswith(".git")
        ]

        # Vérification des sous-dossiers
        for d in dirnames:
            full_dir = os.path.join(dirpath, d)

            # Espace blanc proscrit
            if " " in d:
                errors.append(
                    f"[Espace blanc dans dossier] '{full_dir}' contient un ou plusieurs espaces"
                )

            # Interdiction de Solutions_Devoirs
            if d == "Solutions_Devoirs":
                errors.append(
                    f"[Nom de dossier obsolète] '{full_dir}' doit être nommé 'Devoirs_Solutions'"
                )

        # Vérification des fichiers
        for f in filenames:
            full_file = os.path.join(dirpath, f)

            # Espace blanc proscrit
            if " " in f:
                errors.append(
                    f"[Espace blanc dans fichier] '{full_file}' contient un ou plusieurs espaces"
                )

            # Vérification des suffixes de carnets de solution
            if f.endswith(".ipynb"):
                if f.endswith("-Solutions.ipynb"):
                    errors.append(
                        f"[Suffixe au pluriel interdit] '{full_file}' doit se terminer par '-Solution.ipynb'"
                    )
                elif f.endswith("-solution.ipynb"):
                    errors.append(
                        f"[Suffixe en minuscules interdit] '{full_file}' doit se terminer par '-Solution.ipynb'"
                    )

    return errors


def main():
    root_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    print(
        f"=== Vérification des conventions de nommage dans '{root_dir}' ===",
        flush=True,
    )

    errors = check_naming_conventions(root_dir)

    if errors:
        print("\n" + "!" * 80, file=sys.stderr, flush=True)
        print(
            f"  ÉCHEC : {len(errors)} violation(s) des conventions de nommage détectée(s) :",
            file=sys.stderr,
            flush=True,
        )
        print("!" * 80, file=sys.stderr, flush=True)
        for err in errors:
            print(f"  - {err}", file=sys.stderr, flush=True)
        print("!" * 80 + "\n", file=sys.stderr, flush=True)
        sys.exit(1)
    else:
        print(
            "SUCCÈS : Toutes les conventions de nommage des répertoires et fichiers sont respectées.",
            flush=True,
        )
        sys.exit(0)


if __name__ == "__main__":
    main()
