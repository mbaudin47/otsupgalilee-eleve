# -*- coding: utf-8 -*-
"""
Display a summary table of test execution durations sorted from slowest to fastest.

Examples
--------
$ python3 print-durations.py [durations_csv_file] [--top N] [--all] [--wall-clock seconds]
"""

import argparse
import csv
import os
import sys


def print_durations_report(csv_file, top_n=20, show_all=False, wall_time=None):
    """
    Read test durations from CSV and display a formatted summary table.
    """
    if not os.path.exists(csv_file):
        print(f"Durations file '{csv_file}' not found.", file=sys.stderr)
        return

    records = []
    with open(csv_file, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        for row in reader:
            if len(row) >= 4:
                file_type, filepath, duration_str, status = row[:4]
                try:
                    duration = float(duration_str)
                    records.append(
                        {
                            "type": file_type,
                            "file": filepath,
                            "duration": duration,
                            "status": status,
                        }
                    )
                except ValueError:
                    continue

    if not records:
        print("No test duration records found.")
        return

    # Sort descending by duration
    records.sort(key=lambda r: r["duration"], reverse=True)

    total_files = len(records)
    total_cpu_time = sum(r["duration"] for r in records)
    avg_time = total_cpu_time / total_files if total_files > 0 else 0.0
    max_time = records[0]["duration"]
    min_time = records[-1]["duration"]

    # Check for failed tests and alert prominently
    failed_records = [r for r in records if r["status"] == "FAILED"]
    if failed_records:
        print("\n" + "!" * 80, file=sys.stderr, flush=True)
        print(
            f"  ATTENTION : {len(failed_records)} TEST(S) EN ÉCHEC (FAILED)",
            file=sys.stderr,
            flush=True,
        )
        print("!" * 80, file=sys.stderr, flush=True)
        for r in failed_records:
            print(
                f"  - [{r['type']}] {r['file']} ({r['duration']:.2f} s)",
                file=sys.stderr,
                flush=True,
            )
        print("!" * 80 + "\n", file=sys.stderr, flush=True)

    # Number of items to display
    display_records = records if show_all else records[:top_n]

    header_title = (
        f"CLASSEMENT DES TESTS PAR DURÉE (TOP {len(display_records)} DES PLUS LENTS)"
        if not show_all
        else f"CLASSEMENT DE TOUS LES TESTS PAR DURÉE ({total_files} FICHIERS)"
    )

    print("\n" + "=" * 80, flush=True)
    print(header_title, flush=True)
    print("=" * 80, flush=True)
    print(
        f"{'Rang':<5} {'Durée (s)':<11} {'Part (%)':<10} {'Statut':<8} {'Type':<10} {'Fichier'}",
        flush=True,
    )
    print("-" * 80, flush=True)

    for rank, rec in enumerate(display_records, 1):
        pct = (
            (rec["duration"] / total_cpu_time * 100)
            if total_cpu_time > 0
            else 0.0
        )
        print(
            f"{rank:<5} {rec['duration']:<11.2f} {pct:<10.1f} {rec['status']:<8} {rec['type']:<10} {rec['file']}",
            flush=True,
        )

    # Detect physical and allocated CPUs
    cpus_physical = os.cpu_count() or 1
    try:
        cpus_allocated = len(os.sched_getaffinity(0))
    except (AttributeError, OSError):
        cpus_allocated = cpus_physical

    print("-" * 80, flush=True)
    print("Statistiques globales :", flush=True)
    print(f"  - Total fichiers testés        : {total_files}", flush=True)
    print(f"  - Durée cumulée (temps CPU)   : {total_cpu_time:.2f} s", flush=True)

    if wall_time and wall_time > 0:
        cpus_effective = total_cpu_time / wall_time
        efficiency = (
            (cpus_effective / cpus_allocated) * 100 if cpus_allocated > 0 else 0.0
        )
        print(f"  - Durée réelle (wall-clock)   : {wall_time:.2f} s", flush=True)
        print(
            f"  - CPUs alloués par le système : {cpus_allocated} (sur {cpus_physical} cœurs physiques)",
            flush=True,
        )
        print(
            f"  - CPUs effectifs mobilisés    : {cpus_effective:.2f} cœurs (efficacité : {efficiency:.1f} %)",
            flush=True,
        )

    print(f"  - Durée moyenne par fichier   : {avg_time:.2f} s", flush=True)
    print(
        f"  - Fichier le plus rapide      : {min_time:.2f} s ({records[-1]['file']})",
        flush=True,
    )
    print(
        f"  - Fichier le plus lent        : {max_time:.2f} s ({records[0]['file']})",
        flush=True,
    )
    print("=" * 80 + "\n", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Affiche le tableau récapitulatif des durées d'exécution des tests."
    )
    parser.add_argument(
        "csv_file",
        nargs="?",
        default="tests/.durations.csv",
        help="Chemin du fichier CSV des durées (défaut: tests/.durations.csv)",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=20,
        help="Nombre de scripts les plus lents à afficher (défaut: 20)",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Afficher l'intégralité des scripts sans troncature",
    )
    parser.add_argument(
        "--wall-clock",
        "--wall-time",
        dest="wall_time",
        type=float,
        default=None,
        help="Durée réelle totale écoulée (wall-clock time) en secondes",
    )
    args = parser.parse_args()

    print_durations_report(
        args.csv_file,
        top_n=args.top,
        show_all=args.all,
        wall_time=args.wall_time,
    )
