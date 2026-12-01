"""The three lockfiles agree. uv.lock serves `uv sync --locked` (the README's install); requirements.lock and requirements-dev.lock serve
hash-checked pip installs (CI). They must pin the same packages at the same versions, so whichever way the project is installed, the
tested versions are the ones that run."""
import re
import tomllib

from docsdue_mcp._paths import ROOT


def _norm(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def _pins(path):
    text = (ROOT / path).read_text(encoding="utf-8")
    return {_norm(m[1]): m[2] for m in re.finditer(r"^([A-Za-z0-9_.-]+)==([^ \\\s]+)", text, re.M)}


def test_uv_lock_pins_exactly_the_dev_lockfile():
    lock = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
    uv = {_norm(p["name"]): p["version"] for p in lock["package"] if "registry" in p.get("source", {})}
    assert uv == _pins("requirements-dev.lock")


def test_runtime_lockfile_is_the_dev_lockfile_minus_test_tools():
    runtime, dev = _pins("requirements.lock"), _pins("requirements-dev.lock")
    assert {k: dev[k] for k in runtime} == runtime                       # every runtime pin, same version in the dev lockfile
    assert set(dev) - set(runtime) == {"colorama", "iniconfig", "packaging", "pluggy", "pygments", "pytest", "ruff"}
    assert {"mcp", "pyyaml"} <= set(runtime) and "pytest" not in runtime and "ruff" not in runtime
