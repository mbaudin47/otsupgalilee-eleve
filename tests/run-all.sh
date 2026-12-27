#!/bin/sh
#
# Example
# -------
# $ cd tests
# $ bash run-all.sh
#

set -x

echo "Python interpreter"
echo `which python`
echo "OpenTURNS version"
python -c "import openturns; print(openturns.__version__); exit()"

# Run tests
cd ..

T_START=$(date +%s)
status=0
DURATIONS_FILE="tests/.durations.csv"
N_JOBS="${N_JOBS:-$(nproc 2>/dev/null || echo 4)}"
rm -f "$DURATIONS_FILE"

# Execute IPython Notebooks in all subdirectories
python tests/find-ipynb-files.py . 200 -j "$N_JOBS" --durations-file "$DURATIONS_FILE" || status=1

# Execute Python scripts in all subdirectories
for d in 0-Deroulement 1-Intro-OT 2-Quantification 3-Propagation 4-Sensibilite 5-Chaos 6-krigeage 8-Calage 9-Fiabilite; do
    python tests/find-py-files.py "$d" -j "$N_JOBS" --durations-file "$DURATIONS_FILE" || status=1
done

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
