# -*- coding: utf-8 -*-
"""
Shared utilities for test runner scripts (find-ipynb-files.py and find-py-files.py).
"""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import csv
import os
import sys
import time
import warnings


def get_default_jobs(maximum_number_of_jobs=4):
    """
    Determine a safe default number of parallel workers.
    Caps at maximum_number_of_jobs (default: 4) to avoid Out-Of-Memory (OOM / SIGKILL)
    in containerized CI environments (where os.cpu_count() reports the physical host's
    36 or 64 CPUs, but container RAM is only 4-8 GB).
    """
    try:
        cpus = len(os.sched_getaffinity(0))
    except (AttributeError, OSError):
        cpus = os.cpu_count() or 1
    return max(1, min(cpus, maximum_number_of_jobs))


def discover_files(dirname, extension, exclude_patterns=None):
    """
    Search recursively for files with the given extension in dirname,
    ignoring directories matching exclude_patterns.
    Returns a sorted list of file paths.
    """
    if exclude_patterns is None:
        exclude_patterns = [".ipynb_checkpoints", "__pycache__"]

    discovered = []
    for dirpath, dirnames, filenames in os.walk(dirname):
        if any(pat in dirpath for pat in exclude_patterns):
            continue
        for shortfilename in filenames:
            filename, fileExtension = os.path.splitext(shortfilename)
            if fileExtension == extension:
                fullfile = os.path.join(dirpath, shortfilename)
                discovered.append(fullfile)

    discovered.sort()
    return discovered


def export_durations_to_csv(timing_records, durations_file):
    """
    Append timing records (file_type, fullfile, elapsed, success) to a CSV file.
    """
    if not durations_file:
        return
    dir_durations = os.path.dirname(os.path.abspath(durations_file))
    if dir_durations:
        os.makedirs(dir_durations, exist_ok=True)
    with open(durations_file, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        for file_type, fullfile, success, elapsed in timing_records:
            status_str = "OK" if success else "FAILED"
            writer.writerow(
                [file_type, fullfile, f"{elapsed:.3f}", status_str]
            )


def run_test_suite(
    files_to_test,
    total_files,
    execute_fn,
    file_type="file",
    n_jobs=None,
    maximum_number_of_files=100,
    durations_file=None,
    maximum_number_of_jobs=4,
):
    """
    Execute a list of test files either sequentially or in parallel,
    recording execution durations, displaying real-time progress,
    and raising an exception at the end if any test failed.
    """
    if n_jobs is None or n_jobs <= 0:
        n_jobs = get_default_jobs(maximum_number_of_jobs=maximum_number_of_jobs)
    n_jobs = min(n_jobs, max(len(files_to_test), 1))

    print(
        f"Executing {len(files_to_test)} {file_type}(s) with {n_jobs} parallel worker(s)...",
        flush=True,
    )

    failed_files = []
    timing_records = []
    t_start = time.time()

    if n_jobs == 1 or len(files_to_test) <= 1:
        for idx, fullfile in enumerate(files_to_test):
            print(f"({idx}) {fullfile}", flush=True)
            _, success, elapsed, stderr = execute_fn(fullfile)
            timing_records.append((file_type, fullfile, success, elapsed))
            if success:
                print(f"OK ({elapsed:.2f} s)", flush=True)
            else:
                print(
                    f"FAILED ({elapsed:.2f} s)\n{stderr}",
                    file=sys.stderr,
                    flush=True,
                )
                failed_files.append(fullfile)
    else:
        with ProcessPoolExecutor(max_workers=n_jobs) as executor:
            future_to_file = {
                executor.submit(execute_fn, f): f for f in files_to_test
            }
            completed_count = 0
            for future in as_completed(future_to_file):
                fullfile, success, elapsed, stderr = future.result()
                completed_count += 1
                timing_records.append((file_type, fullfile, success, elapsed))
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
                    failed_files.append(fullfile)

    total_time = time.time() - t_start

    if durations_file:
        export_durations_to_csv(timing_records, durations_file)

    print("-" * 60, flush=True)
    print("Number of tested files:", len(files_to_test), flush=True)
    print("Total number of files found:", total_files, flush=True)
    print("Passed:", len(files_to_test) - len(failed_files), flush=True)
    print("Failed:", len(failed_files), flush=True)
    print(f"Total elapsed time: {total_time:.2f} s", flush=True)

    if total_files > maximum_number_of_files:
        skipped = total_files - len(files_to_test)
        msg = (
            f"WARNING: Found {total_files} {file_type} files, but only {len(files_to_test)} "
            f"were tested because maximumNumberOfFiles={maximum_number_of_files}. "
            f"{skipped} {file_type}(s) were skipped!"
        )
        print(msg, file=sys.stderr, flush=True)
        warnings.warn(msg, UserWarning)

    if failed_files:
        print("=" * 60, file=sys.stderr, flush=True)
        print(f"SUMMARY OF FAILED {file_type.upper()}S:", file=sys.stderr, flush=True)
        for failed_file in failed_files:
            print(f"  - {failed_file}", file=sys.stderr, flush=True)
        print("=" * 60, file=sys.stderr, flush=True)
        raise RuntimeError(
            f"{len(failed_files)} {file_type}(s) failed during execution."
        )

    return None


def build_arg_parser(description, default_max_files=100):
    """
    Build a standard argparse.ArgumentParser for test finder scripts.
    """
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("dirname", help="Directory to search for files")
    parser.add_argument(
        "maximumNumberOfFiles",
        nargs="?",
        type=int,
        default=default_max_files,
        help=f"Maximum number of files to execute (default: {default_max_files})",
    )
    parser.add_argument(
        "-j",
        "--jobs",
        type=int,
        default=None,
        help="Number of parallel workers (default: min(cpus, 4))",
    )
    parser.add_argument(
        "--durations-file",
        default=None,
        help="Fichier CSV pour enregistrer les durées d'exécution",
    )
    return parser
