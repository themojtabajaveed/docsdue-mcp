"""Make the tests exercise THIS checkout's code, never another installed copy: put this repository's src/ first on sys.path for
in-process tests. The stdio helper passes the same path to the server subprocess (see helpers.server_params)."""
import pathlib
import sys

SRC = str(pathlib.Path(__file__).resolve().parents[1] / "src")
if sys.path[:1] != [SRC]:
    sys.path.insert(0, SRC)
