# -*- coding: utf-8 -*-
"""
Find Python script files in the directory, and subdirectories.

Examples
--------
$ python3 find-py-files.py <directoryname> [maximumNumberOfFiles] [-j jobs] [--durations-file file]
"""

import os
import subprocess
import sys
import time

tests_dir = os.path.dirname(os.path.abspath(__file__))
if tests_dir not in sys.path:
    sys.path.insert(0, tests_dir)

from test_utils import (
    build_arg_parser,
    discover_files,
    run_test_suite,
)


def executePythonScript(pythonFile):
    """
    Execute the given Python script file using sys.executable.
    Returns (pythonFile, returncode == 0, elapsed_time, stderr_output).
    """
    dirname = os.path.dirname(pythonFile)
    basename = os.path.basename(pythonFile)
    command = [sys.executable, basename]
    t0 = time.time()
    try:
        res = subprocess.run(
            command,
            cwd=dirname if dirname else None,
            capture_output=True,
            text=True,
        )
        returncode = res.returncode
        stderr = res.stderr
    except Exception as e:
        returncode = 1
        stderr = str(e)

    elapsed = time.time() - t0
    success = returncode == 0
    return pythonFile, success, elapsed, stderr


def findPythonFiles(
    dirname,
    maximumNumberOfFiles=100,
    n_jobs=None,
    durations_file=None,
    maximum_number_of_jobs=4,
):
    """
    Cherche la liste des fichiers .py dans le répertoire courant.
    Exécute tous les scripts en parallèle et ne s'arrête pas à la première erreur.
    Lève une exception à la fin si au moins un script a échoué.
    """
    print("+ Searching in ", dirname, "...", flush=True)
    all_scripts = discover_files(dirname, ".py")
    total_files = len(all_scripts)
    files_to_test = all_scripts[:maximumNumberOfFiles]

    return run_test_suite(
        files_to_test=files_to_test,
        total_files=total_files,
        execute_fn=executePythonScript,
        file_type="script",
        n_jobs=n_jobs,
        maximum_number_of_files=maximumNumberOfFiles,
        durations_file=durations_file,
        maximum_number_of_jobs=maximum_number_of_jobs,
    )


if __name__ == "__main__":
    parser = build_arg_parser(
        "Find and execute Python script files in parallel.",
        default_max_files=100,
    )
    args = parser.parse_args()

    print(f"dirname = {args.dirname}", flush=True)
    print("CWD = ", os.getcwd(), flush=True)
    findPythonFiles(
        args.dirname,
        maximumNumberOfFiles=args.maximumNumberOfFiles,
        n_jobs=args.jobs,
        durations_file=args.durations_file,
    )
