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

    for nbfiles, fullfile in enumerate(files_to_test):
        print("(%d) %-40s" % (nbfiles, fullfile))
        executeIpythonNotebook(fullfile)

    print("Number of tested files:", len(files_to_test))
    print("Total number of files found:", total_files)

    if total_files > maximumNumberOfFiles:
        skipped = total_files - len(files_to_test)
        msg = (
            f"WARNING: Found {total_files} notebook files, but only {len(files_to_test)} "
            f"were tested because maximumNumberOfFiles={maximumNumberOfFiles}. "
            f"{skipped} notebook(s) were skipped!"
        )
        print(msg, file=sys.stderr)
        warnings.warn(msg, UserWarning)

    return None


def executeIpythonNotebook(ipythonNBFile):
    """
    Execute the given notebook file.
    This function fails if the execution fails.
    Generates a temporary script which is deleted afterwards.
    """
    print("+ Testing ", ipythonNBFile)
    dirname = os.path.dirname(ipythonNBFile)
    # 1. Got into the directory
    cwd = os.getcwd()
    os.chdir(dirname)
    basename = os.path.basename(ipythonNBFile)
    # 2. Execute the notebook
    command = (
        "jupyter nbconvert --ExecutePreprocessor.timeout=300 --to notebook --execute "
    )
    command += '"' + basename + '"'
    print(command)
    returncode = os.system(command)
    if returncode != 0:
        raise ValueError("Wrong return code = %s" % (returncode))
    print("OK")
    # 3. Delete the temporary generated NB file
    filename, fileExtension = os.path.splitext(basename)
    convertNBFile = filename + ".nbconvert" + fileExtension
    print("Delete ", convertNBFile)
    os.remove(convertNBFile)
    # 4. Go back where we come from
    os.chdir(cwd)
    return None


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
