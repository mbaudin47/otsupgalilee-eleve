# -*- coding: utf-8 -*-
"""
Find Python script files in the directory, and subdirectories.

Examples
--------
$ python3 find-py-files.py <directoryname> [maximumNumberOfFiles]
"""

import os
import sys
import warnings


def findPythonScriptFiles(dirname, maximumNumberOfFiles=100):
    """
    Cherche la liste des fichiers .py dans le répertoire courant.
    Exécute tous les scripts et ne s'arrête pas à la première erreur.
    Lève une exception à la fin si au moins un script a échoué.
    """
    print("+ Searching in ", dirname, "...")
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

    failed_scripts = []
    for nbfiles, fullfile in enumerate(files_to_test):
        print("(%d) %-40s" % (nbfiles, fullfile))
        success = executePythonScript(fullfile)
        if not success:
            failed_scripts.append(fullfile)

    print("-" * 60)
    print("Number of tested files:", len(files_to_test))
    print("Total number of files found:", total_files)
    print("Passed:", len(files_to_test) - len(failed_scripts))
    print("Failed:", len(failed_scripts))

    if total_files > maximumNumberOfFiles:
        skipped = total_files - len(files_to_test)
        msg = (
            f"WARNING: Found {total_files} Python script files, but only {len(files_to_test)} "
            f"were tested because maximumNumberOfFiles={maximumNumberOfFiles}. "
            f"{skipped} script(s) were skipped!"
        )
        print(msg, file=sys.stderr)
        warnings.warn(msg, UserWarning)

    if failed_scripts:
        print("=" * 60, file=sys.stderr)
        print("SUMMARY OF FAILED PYTHON SCRIPTS:", file=sys.stderr)
        for failed_file in failed_scripts:
            print(f"  - {failed_file}", file=sys.stderr)
        print("=" * 60, file=sys.stderr)
        raise RuntimeError(
            f"{len(failed_scripts)} script(s) failed during execution."
        )

    return None


def executePythonScript(pythonFile):
    """
    Execute the given Python script file.
    Returns True if successful, False otherwise.
    Generates a temporary script which is deleted afterwards.
    """
    print("+ Testing ", pythonFile)
    dirname = os.path.dirname(pythonFile)
    basename = os.path.basename(pythonFile)
    cwd = os.getcwd()
    returncode = 1
    try:
        if dirname:
            os.chdir(dirname)
        command = "python "
        command += '"' + basename + '"'
        print(command)
        returncode = os.system(command)
    finally:
        os.chdir(cwd)

    if returncode != 0:
        print(
            f"FAILED: {pythonFile} (return code = {returncode})",
            file=sys.stderr,
        )
        return False

    print("OK")
    return True


if __name__ == "__main__":
    if len(sys.argv) < 2 or len(sys.argv) > 3:
        print("Number of arguments=%d" % (len(sys.argv)))
        print("Arguments=%s" % (sys.argv))
        raise Exception("find-py-files.py <directoryname> [maximumNumberOfFiles]")

    dirname = sys.argv[1]
    maximumNumberOfFiles = int(sys.argv[2]) if len(sys.argv) == 3 else 100
    print(f"dirname = {dirname}")
    print(f"CWD = {os.getcwd()}")
    findPythonScriptFiles(dirname, maximumNumberOfFiles=maximumNumberOfFiles)
