# -*- coding: utf-8 -*-
"""
Find Ipython Notebook files in the directory, and subdirectories.

Examples
--------
$ python3 find-ipynb-files.py <directoryname> [maximumNumberOfFiles] [-j jobs] [--durations-file file]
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


def executeIpythonNotebook(ipythonNBFile, max_retries=3):
    """
    Execute the given notebook file using jupyter nbconvert.
    Retries automatically in case of ephemeral ZMQ port collision or kernel startup failure.
    Returns (ipythonNBFile, returncode == 0, elapsed_time, stderr_output).
    Generates a temporary script which is deleted afterwards.
    """
    dirname = os.path.dirname(ipythonNBFile)
    basename = os.path.basename(ipythonNBFile)
    command = [
        sys.executable,
        "-m",
        "jupyter",
        "nbconvert",
        "--ExecutePreprocessor.timeout=300",
        "--ExecutePreprocessor.kernel_name=python3",
        "--to",
        "notebook",
        "--execute",
        basename,
    ]
    t0 = time.time()
    returncode = 1
    stderr = ""
    for attempt in range(max_retries):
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
        finally:
            filename, fileExtension = os.path.splitext(basename)
            convertNBFile = os.path.join(
                dirname, filename + ".nbconvert" + fileExtension
            )
            if os.path.exists(convertNBFile):
                try:
                    os.remove(convertNBFile)
                except OSError:
                    pass

        if returncode == 0:
            break

        # Check for ephemeral kernel startup race condition or ZMQ port collision
        is_port_collision = (
            "Address already in use" in stderr
            or "Kernel died before replying" in stderr
        )
        if is_port_collision and attempt < max_retries - 1:
            time.sleep(1.0 * (attempt + 1))
            continue

        break

    elapsed = time.time() - t0
    success = returncode == 0
    return ipythonNBFile, success, elapsed, stderr


def findIpythonNotebookfiles(
    dirname,
    maximumNumberOfFiles=100,
    n_jobs=None,
    durations_file=None,
    maximum_number_of_jobs=4,
):
    """
    Cherche la liste des fichiers .ipynb dans le répertoire courant.
    Exécute tous les notebooks en parallèle et ne s'arrête pas à la première erreur.
    Lève une exception à la fin si au moins un notebook a échoué.
    """
    print("+ Searching in ", dirname, "...", flush=True)
    all_notebooks = discover_files(dirname, ".ipynb")
    total_files = len(all_notebooks)
    files_to_test = all_notebooks[:maximumNumberOfFiles]

    return run_test_suite(
        files_to_test=files_to_test,
        total_files=total_files,
        execute_fn=executeIpythonNotebook,
        file_type="notebook",
        n_jobs=n_jobs,
        maximum_number_of_files=maximumNumberOfFiles,
        durations_file=durations_file,
        maximum_number_of_jobs=maximum_number_of_jobs,
    )


if __name__ == "__main__":
    parser = build_arg_parser(
        "Find and execute IPython notebook files in parallel.",
        default_max_files=100,
    )
    args = parser.parse_args()

    print(f"dirname = {args.dirname}", flush=True)
    print("CWD = ", os.getcwd(), flush=True)
    findIpythonNotebookfiles(
        args.dirname,
        maximumNumberOfFiles=args.maximumNumberOfFiles,
        n_jobs=args.jobs,
        durations_file=args.durations_file,
    )
