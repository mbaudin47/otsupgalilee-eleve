# -*- coding: utf-8 -*-
"""
Find Ipython Notebook files in the directory, and subdirectories.

Examples
--------
$ python3 find-ipynb-files.py <directoryname> [maximumNumberOfFiles] [-j jobs] [--durations-file file]
"""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import csv
import os
import subprocess
import sys
import time
import warnings


def get_default_jobs():
    """
    Determine a safe default number of parallel workers.
    Caps at 4 by default to avoid Out-Of-Memory (OOM / SIGKILL) in containerized CI environments
    (where os.cpu_count() reports the physical host's 36 or 64 CPUs, but container RAM is only 4-7 GB).
    """
    try:
        cpus = len(os.sched_getaffinity(0))
    except (AttributeError, OSError):
        cpus = os.cpu_count() or 1
    return max(1, min(cpus, 4))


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
    dirname, maximumNumberOfFiles=100, n_jobs=None, durations_file=None
):
    """
    Cherche la liste des fichiers .ipynb dans le répertoire courant.
    Exécute tous les notebooks en parallèle et ne s'arrête pas à la première erreur.
    Lève une exception à la fin si au moins un notebook a échoué.
    """
    print("+ Searching in ", dirname, "...", flush=True)
    all_notebooks = []
    for dirpath, dirnames, filenames in os.walk(dirname):
        for shortfilename in filenames:
            filename, fileExtension = os.path.splitext(shortfilename)
            if (fileExtension == ".ipynb") and (".ipynb_checkpoints" not in dirpath):
                fullfile = os.path.join(dirpath, shortfilename)
                all_notebooks.append(fullfile)

    all_notebooks.sort()
    total_files = len(all_notebooks)
    files_to_test = all_notebooks[:maximumNumberOfFiles]

    if n_jobs is None or n_jobs <= 0:
        n_jobs = get_default_jobs()
    n_jobs = min(n_jobs, max(len(files_to_test), 1))

    print(
        f"Executing {len(files_to_test)} notebook(s) with {n_jobs} parallel worker(s)...",
        flush=True,
    )

    failed_notebooks = []
    timing_records = []
    t_start = time.time()

    if n_jobs == 1 or len(files_to_test) <= 1:
        for idx, fullfile in enumerate(files_to_test):
            print(f"({idx}) {fullfile}", flush=True)
            _, success, elapsed, stderr = executeIpythonNotebook(fullfile)
            timing_records.append((fullfile, success, elapsed))
            if success:
                print(f"OK ({elapsed:.2f} s)", flush=True)
            else:
                print(f"FAILED ({elapsed:.2f} s)\n{stderr}", file=sys.stderr, flush=True)
                failed_notebooks.append(fullfile)
    else:
        with ProcessPoolExecutor(max_workers=n_jobs) as executor:
            future_to_file = {
                executor.submit(executeIpythonNotebook, f): f
                for f in files_to_test
            }
            completed_count = 0
            for future in as_completed(future_to_file):
                fullfile, success, elapsed, stderr = future.result()
                completed_count += 1
                timing_records.append((fullfile, success, elapsed))
                if success:
                    print(
                        f"({completed_count}/{len(files_to_test)}) OK: {fullfile} ({elapsed:.2f} s)",
                        flush=True,
                    )
                else:
                    print(
                        f"({completed_count}/{len(files_to_test)}) FAILED: {fullfile} ({elapsed:.2f} s)\n{stderr}",
                        file=sys.stderr,
                        flush=True,
                    )
                    failed_notebooks.append(fullfile)

    total_time = time.time() - t_start

    # Export durations to CSV if requested
    if durations_file:
        dir_durations = os.path.dirname(os.path.abspath(durations_file))
        if dir_durations:
            os.makedirs(dir_durations, exist_ok=True)
        with open(durations_file, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            for fullfile, success, elapsed in timing_records:
                status_str = "OK" if success else "FAILED"
                writer.writerow(
                    ["notebook", fullfile, f"{elapsed:.3f}", status_str]
                )

    print("-" * 60, flush=True)
    print("Number of tested files:", len(files_to_test), flush=True)
    print("Total number of files found:", total_files, flush=True)
    print("Passed:", len(files_to_test) - len(failed_notebooks), flush=True)
    print("Failed:", len(failed_notebooks), flush=True)
    print(f"Total elapsed time: {total_time:.2f} s", flush=True)

    if total_files > maximumNumberOfFiles:
        skipped = total_files - len(files_to_test)
        msg = (
            f"WARNING: Found {total_files} notebook files, but only {len(files_to_test)} "
            f"were tested because maximumNumberOfFiles={maximumNumberOfFiles}. "
            f"{skipped} notebook(s) were skipped!"
        )
        print(msg, file=sys.stderr, flush=True)
        warnings.warn(msg, UserWarning)

    if failed_notebooks:
        print("=" * 60, file=sys.stderr, flush=True)
        print("SUMMARY OF FAILED NOTEBOOKS:", file=sys.stderr, flush=True)
        for failed_file in failed_notebooks:
            print(f"  - {failed_file}", file=sys.stderr, flush=True)
        print("=" * 60, file=sys.stderr, flush=True)
        raise RuntimeError(
            f"{len(failed_notebooks)} notebook(s) failed during execution."
        )

    return None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Find and execute IPython notebook files in parallel."
    )
    parser.add_argument("dirname", help="Directory to search for notebooks")
    parser.add_argument(
        "maximumNumberOfFiles",
        nargs="?",
        type=int,
        default=100,
        help="Maximum number of notebooks to execute (default: 100)",
    )
    parser.add_argument(
        "-j",
        "--jobs",
        type=int,
        default=None,
        help="Number of parallel workers (default: min(cpus, 4) to prevent OOM in CI)",
    )
    parser.add_argument(
        "--durations-file",
        default=None,
        help="Fichier CSV pour enregistrer les durées d'exécution",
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
