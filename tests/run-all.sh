#!/bin/sh
#
# Example
# -------
# $ cd tests
# $ bash run-all.sh                      # Runs all chapters
# $ bash run-all.sh 1-Intro-OT 8-Calage  # Runs specific chapters
#

set -x

echo "Python interpreter"
echo `which python`
echo "OpenTURNS version"
python -c "import openturns; print(openturns.__version__); exit()"

# Run tests from repository root
SCRIPT_DIR=$(cd "$(dirname "$0")" && pwd)
REPO_ROOT=$(cd "$SCRIPT_DIR/.." && pwd)
cd "$REPO_ROOT"

# Check repository and file naming conventions
python tests/check-naming-conventions.py || status=1

T_START=$(date +%s)
status=0
DURATIONS_FILE="tests/.durations.csv"
N_JOBS="${N_JOBS:-$(nproc 2>/dev/null || echo 4)}"
rm -f "$DURATIONS_FILE"

if [ $# -eq 0 ]; then
    # Default mode: execute all notebooks across the entire repository
    python tests/find-ipynb-files.py . 200 -j "$N_JOBS" --durations-file "$DURATIONS_FILE" || status=1

    # Execute Python scripts in all known subdirectories
    for d in 0-Deroulement 1-Intro-OT 2-Quantification 3-Propagation 4-Sensibilite 5-Chaos 6-krigeage 7-SALOME-OT 8-Calage 9-Fiabilite; do
        python tests/find-py-files.py "$d" -j "$N_JOBS" --durations-file "$DURATIONS_FILE" || status=1
    done
else
    # Sharded / targeted mode: execute only specified target directories
    for target_dir in "$@"; do
        if [ -d "$target_dir" ]; then
            python tests/find-ipynb-files.py "$target_dir" 200 -j "$N_JOBS" --durations-file "$DURATIONS_FILE" || status=1
            python tests/find-py-files.py "$target_dir" -j "$N_JOBS" --durations-file "$DURATIONS_FILE" || status=1
        else
            echo "[-] Répertoire cible ignoré (inexistant) : $target_dir"
        fi
    done
fi

T_END=$(date +%s)
TOTAL_WALL_TIME=$((T_END - T_START))

# Print summary table of execution durations with effective CPU usage
if [ -f "$DURATIONS_FILE" ]; then
    python tests/print-durations.py "$DURATIONS_FILE" --wall-clock "$TOTAL_WALL_TIME"
fi

if [ $status -ne 0 ]; then
    echo "=================================================="
    echo "=== CI TEST FAILURE: One or more suites failed ==="
    echo "=================================================="
    exit 1
fi

echo "=================================================="
echo "=== CI TEST SUCCESS: All tests passed          ==="
echo "=================================================="
exit 0
