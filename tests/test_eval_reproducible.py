"""The committed adversarial evaluation is exactly what evals/run_adversarial.py produces today: same claims, same outcomes, same table.
A change in the vendored verifier, the bundled documents or the script that moves any number fails here until the files are regenerated
on purpose with `python evals/run_adversarial.py`."""
import importlib.util

from docsdue_mcp._paths import ROOT


def test_committed_adversarial_eval_matches_a_fresh_run():
    spec = importlib.util.spec_from_file_location("run_adversarial", ROOT / "evals" / "run_adversarial.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    md, jsonl = mod.build()
    assert (ROOT / "evals" / "ADVERSARIAL.md").read_text(encoding="utf-8") == md
    assert (ROOT / "evals" / "adversarial_claims.jsonl").read_text(encoding="utf-8") == jsonl
