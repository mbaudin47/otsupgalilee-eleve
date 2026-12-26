#!/usr/bin/env bash
#
# Script de préparation de la version élève :
# Retire tous les dossiers "Solutions" du dépôt Git afin que les élèves
# ne disposent pas des corrigés.
#
set -euo pipefail

# Se positionner à la racine du dépôt Git
REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null || (cd .. && pwd))"
cd "$REPO_ROOT"

echo "=== Préparation de la version élève : suppression des dossiers Solutions ==="

count=0
for dir in [0-9]*/Solutions; do
    if [ -d "$dir" ]; then
        echo "Suppression de : $dir"
        git rm -rf "$dir"
        count=$((count + 1))
    fi
done

if [ "$count" -eq 0 ]; then
    echo "Aucun dossier 'Solutions' trouvé."
else
    echo "Succès : $count dossier(s) 'Solutions' retiré(s) du dépôt."
fi
