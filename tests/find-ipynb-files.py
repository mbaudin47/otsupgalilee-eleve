# -*- coding: utf-8 -*-
"""
Find Ipython Notebook files in the directory, and subdirectories.

Examples
--------
$ python3 find-ipynb-files.py <directoryname> [maximumNumberOfFiles]
"""

import os
import sys
import warnings


def findIpythonNotebookfiles(dirname, maximumNumberOfFiles=100):
    """
    Cherche la liste des fichiers .ipynb dans le répertoire courant.
    Exécute tous les notebooks et ne s'arrête pas à la première erreur.
    Lève une exception à la fin si au moins un notebook a échoué.
    """
    print("+ Searching in ", dirname, "...")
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

    failed_notebooks = []
    for nbfiles, fullfile in enumerate(files_to_test):
        print("(%d) %-40s" % (nbfiles, fullfile))
        success = executeIpythonNotebook(fullfile)
        if not success:
            failed_notebooks.append(fullfile)

    print("-" * 60)
    print("Number of tested files:", len(files_to_test))
    print("Total number of files found:", total_files)
    print("Passed:", len(files_to_test) - len(failed_notebooks))
    print("Failed:", len(failed_notebooks))

    if total_files > maximumNumberOfFiles:
        skipped = total_files - len(files_to_test)
        msg = (
            f"WARNING: Found {total_files} notebook files, but only {len(files_to_test)} "
            f"were tested because maximumNumberOfFiles={maximumNumberOfFiles}. "
            f"{skipped} notebook(s) were skipped!"
        )
        print(msg, file=sys.stderr)
        warnings.warn(msg, UserWarning)

    if failed_notebooks:
        print("=" * 60, file=sys.stderr)
        print("SUMMARY OF FAILED NOTEBOOKS:", file=sys.stderr)
        for failed_file in failed_notebooks:
            print(f"  - {failed_file}", file=sys.stderr)
        print("=" * 60, file=sys.stderr)
        raise RuntimeError(
            f"{len(failed_notebooks)} notebook(s) failed during execution."
        )

    return None


def executeIpythonNotebook(ipythonNBFile):
    """
    Execute the given notebook file.
    Returns True if successful, False otherwise.
    Generates a temporary script which is deleted afterwards.
    """
    print("+ Testing ", ipythonNBFile)
    dirname = os.path.dirname(ipythonNBFile)
    basename = os.path.basename(ipythonNBFile)
    cwd = os.getcwd()
    returncode = 1
    try:
        if dirname:
            os.chdir(dirname)
        command = (
            "jupyter nbconvert --ExecutePreprocessor.timeout=300 --to notebook --execute "
        )
        command += '"' + basename + '"'
        print(command)
        returncode = os.system(command)
    finally:
        filename, fileExtension = os.path.splitext(basename)
        convertNBFile = filename + ".nbconvert" + fileExtension
        if os.path.exists(convertNBFile):
            print("Delete ", convertNBFile)
            os.remove(convertNBFile)
        os.chdir(cwd)

    if returncode != 0:
        print(
            f"FAILED: {ipythonNBFile} (return code = {returncode})",
            file=sys.stderr,
        )
        return False

    print("OK")
    return True


if __name__ == "__main__":
    if len(sys.argv) < 2 or len(sys.argv) > 3:
        print("Number of arguments=%d" % (len(sys.argv)))
        print("Arguments=%s" % (sys.argv))
        raise Exception("find-ipynb-files.py <directoryname> [maximumNumberOfFiles]")

    dirname = sys.argv[1]
    maximumNumberOfFiles = int(sys.argv[2]) if len(sys.argv) == 3 else 100
    print(f"dirname = {dirname}")
    print("CWD = ", os.getcwd())
    findIpythonNotebookfiles(dirname, maximumNumberOfFiles=maximumNumberOfFiles)
