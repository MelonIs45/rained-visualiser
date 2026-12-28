"""Runs a script the way "python script.py" would, for the .exe."""
import os
import runpy
import sys
import traceback


def run(path):
    if sys.stdout is None:      # a program without a console has to pick up the pipe it was given itself
        try:
            sys.stdout = sys.stderr = open(1, "w", encoding="utf-8", closefd=False)
        except OSError:
            sys.stdout = sys.stderr = open(os.devnull, "w")
    code = 0
    try:
        runpy.run_path(path, run_name="__main__")
    except SystemExit as e:
        code = e.code
        if isinstance(code, str):
            print(code)
            code = 1
    except Exception:
        traceback.print_exc()
        code = 1
    sys.stdout.flush()
    return code or 0
