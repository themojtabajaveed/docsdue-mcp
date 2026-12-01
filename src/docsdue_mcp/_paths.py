"""Where the vendored DocsDue code and the bundled data live, resolved from this file's own location.

Claude Desktop and other MCP clients start the server from an arbitrary working directory, so nothing here may depend on the current
directory. The repository layout is fixed: src/docsdue_mcp/_paths.py -> parents[2] is the repository root."""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
VENDOR = ROOT / "vendor" / "docsdue"
DATA = ROOT / "data"


def ensure_vendor_on_path() -> None:
    """Put vendor/docsdue first on sys.path, so DocsDue's own absolute imports (for example `from extraction.prompt import DOC_TYPES`)
    resolve to the vendored, byte-identical files and nothing else."""
    if not (VENDOR / "requirements" / "engine.py").is_file():
        raise RuntimeError(f"vendored DocsDue code not found at {VENDOR}; run the server from a clone of the docsdue-mcp repository")
    v = str(VENDOR)
    if sys.path[:1] != [v]:
        if v in sys.path:
            sys.path.remove(v)
        sys.path.insert(0, v)
