# -*- coding: utf-8 -*-
"""
Find Python script files in the directory, and subdirectories.

Examples
--------
$ python3 find-py-files.py <directoryname> [maximumNumberOfFiles] [-j jobs] [--durations-file file]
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
    Caps at 4 by default to avoid Out-Of-Memory (OOM / SIGKILL) in containerized CI environments.
    """
    try:
        cpus = len(os.sched_getaffinity(0))
    except (AttributeError, OSError):
        cpus = os.cpu_count() or 1
    return max(1, min(cpus, 4))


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


def findPythonScriptFiles(
    dirname, maximumNumberOfFiles=100, n_jobs=None, durations_file=None
):
    """
    Cherche la liste des fichiers .py dans le répertoire courant.
    Exécute tous les scripts en parallèle et ne s'arrête pas à la première erreur.
    Lève une exception à la fin si au moins un script a échoué.
    """
    print("+ Searching in ", dirname, "...", flush=True)
    all_scripts = []
    for dirpath, dirnames, filenames in os.walk(dirname):
        for shortfilename in filenames:
            filename, fileExtension = os.path.splitext(shortfilename)
            if fileExtension == ".py":
                fullfile = os.path.join(dirpath, shortfilename)
                all_scripts.append(fullfile)

    all_scripts.sort()
    total_files = len(all_scripts)
    files_to_test = all_scripts[:maximumNumberOfFiles]

    if not files_to_test:
        print("Number of tested files: 0", flush=True)
        print("Total number of files found: 0", flush=True)
        return None

    if n_jobs is None or n_jobs <= 0:
        n_jobs = get_default_jobs()
    n_jobs = min(n_jobs, max(len(files_to_test), 1))

    print(
        f"Executing {len(files_to_test)} script(s) with {n_jobs} parallel worker(s)...",
        flush=True,
    )

    failed_scripts = []
    timing_records = []
    t_start = time.time()

    if n_jobs == 1 or len(files_to_test) <= 1:
        for idx, fullfile in enumerate(files_to_test):
            print(f"({idx}) {fullfile}", flush=True)
            _, success, elapsed, stderr = executePythonScript(fullfile)
            timing_records.append((fullfile, success, elapsed))
            if success:
                print(f"OK ({elapsed:.2f} s)", flush=True)
            else:
                print(f"FAILED ({elapsed:.2f} s)\n{stderr}", file=sys.stderr, flush=True)
                failed_scripts.append(fullfile)
    else:
        with ProcessPoolExecutor(max_workers=n_jobs) as executor:
            future_to_file = {
                executor.submit(executePythonScript, f): f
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
                    failed_scripts.append(fullfile)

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
                    ["script", fullfile, f"{elapsed:.3f}", status_str]
                )

    print("-" * 60, flush=True)
    print("Number of tested files:", len(files_to_test), flush=True)
    print("Total number of files found:", total_files, flush=True)
    print("Passed:", len(files_to_test) - len(failed_scripts), flush=True)
    print("Failed:", len(failed_scripts), flush=True)
    print(f"Total elapsed time: {total_time:.2f} s", flush=True)

    if total_files > maximumNumberOfFiles:
        skipped = total_files - len(files_to_test)
        msg = (
            f"WARNING: Found {total_files} Python script files, but only {len(files_to_test)} "
            f"were tested because maximumNumberOfFiles={maximumNumberOfFiles}. "
            f"{skipped} script(s) were skipped!"
        )
        print(msg, file=sys.stderr, flush=True)
        warnings.warn(msg, UserWarning)

    if failed_scripts:
        print("=" * 60, file=sys.stderr, flush=True)
        print("SUMMARY OF FAILED PYTHON SCRIPTS:", file=sys.stderr, flush=True)
        for failed_file in failed_scripts:
            print(f"  - {failed_file}", file=sys.stderr, flush=True)
        print("=" * 60, file=sys.stderr, flush=True)
        raise RuntimeError(
            f"{len(failed_scripts)} script(s) failed during execution."
        )

    return None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Find and execute Python script files in parallel."
    )
    parser.add_argument("dirname", help="Directory to search for scripts")
    parser.add_argument(
        "maximumNumberOfFiles",
        nargs="?",
        type=int,
        default=100,
        help="Maximum number of scripts to execute (default: 100)",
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
    print(f"CWD = {os.getcwd()}", flush=True)
    findPythonScriptFiles(
        args.dirname,
        maximumNumberOfFiles=args.maximumNumberOfFiles,
        n_jobs=args.jobs,
        durations_file=args.durations_file,
    )
