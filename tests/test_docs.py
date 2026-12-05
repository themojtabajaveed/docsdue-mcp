"""The README may only state numbers that the repository itself produces. Each claim it makes is recomputed here from its source: the
adversarial table from evals/ADVERSARIAL.md, data counts and the job003 example from the tools, the test count from pytest's own
collection. It also requires the one sentence to read the same in the README, DESIGN.md and the server's instructions, every local link
to resolve, and the word "production" to appear nowhere in the README or DESIGN.md."""
import re
import subprocess
import sys

from docsdue_mcp import core, server
from docsdue_mcp._paths import ROOT

README = (ROOT / "README.md").read_text(encoding="utf-8")
DESIGN = (ROOT / "DESIGN.md").read_text(encoding="utf-8")
ADVERSARIAL = (ROOT / "evals" / "ADVERSARIAL.md").read_text(encoding="utf-8")
SENTENCE = ("In this MCP server the model only reads and claims; deterministic DocsDue code checks every quoted claim and makes every "
            "checklist decision.")


def adversarial_rows():
    rows = {}
    for line in ADVERSARIAL.splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) == 9 and cells[0] in ("exact", "one_digit_changed", "wrong_page", "paraphrased", "injected"):
            rows[cells[0]] = {"n": int(cells[1]), "detection": cells[6], "own": cells[7], "false_alarm": cells[8]}
    return rows


def test_readme_adversarial_numbers_are_the_committed_eval_numbers():
    r = adversarial_rows()
    assert set(r) == {"exact", "one_digit_changed", "wrong_page", "paraphrased", "injected"}
    total = sum(x["n"] for x in r.values())
    assert f"{total} claims generated mechanically" in README and f"the {total} claims are generated" in ADVERSARIAL
    for k, label in (("one_digit_changed", "One digit changed"), ("wrong_page", "Right quote, wrong page"), ("paraphrased", "Paraphrased quote")):
        flag = r[k]["own"].split("`")[1]
        assert f"| {label} ({r[k]['n']}) | {r[k]['detection'].replace(' (', ' detected (')}, each by `{flag}` |" in README, k
        assert r[k]["own"].endswith(f" {r[k]['n']}/{r[k]['n']}")              # "each by" is only true if every detection carried the flag
    fa = r["exact"]["false_alarm"]                                             # e.g. "13.5% (31/230)"
    assert f"| Correct claims copied exactly ({r['exact']['n']}) | {fa.replace(' (', ' false alarms (')} |" in README
    det = r["injected"]["detection"]                                           # e.g. "50.0% (2/4)"
    assert f"| Injected lines from the adversarial document ({r['injected']['n']}) | {det.replace(' (', ' detected (')} |" in README
    words = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
    small = [k for k in ("exact", "one_digit_changed", "wrong_page", "paraphrased", "injected") if r[k]["n"] < 10]
    names = [k.replace("_", "-") for k in small]
    if len(small) == 1:
        assert f"the {names[0]} class has {words[r[small[0]]['n']]} claims" in README
    elif len({r[k]["n"] for k in small}) == 1:
        assert f"the {' and '.join(names)} classes have {words[r[small[0]]['n']]} claims each" in README
    else:
        for k, name in zip(small, names, strict=True):
            assert f"the {name} class has {words[r[k]['n']]} claims" in README, k


def test_readme_data_counts_and_examples_are_what_the_tools_return():
    listing = core.list_demo_jobs()
    assert f"The {len(listing['jobs'])} synthetic jobs" in README and f"the {len(listing['documents'])} synthetic document IDs" in README
    assert f"**Checklist: {len(listing['jobs'])}/{len(listing['jobs'])}.**" in README
    s = core.get_checklist("job003")["summary"]
    assert f"`job003` gives {s['complete']} complete, {s['missing']} missing, {s['unclear']} unclear, {s['not_applicable']} not applicable" in README
    before = core.get_checklist("job003", "before_review_noisy")["summary"]
    assert before["complete"] == 0 and before["unclear"] == 3 and "all three records to collect are `unclear`" in README
    assert core.check_quote("dev-001", "total", "GBP: 1812.13", 1, "Total GBP: 1812.13")["status"] == "verified"
    assert core.check_quote("dev-001", "total", "GBP: 1812.31", 1, "Total GBP: 1812.31")["flags"] == ["quote_not_found"]
    # The stated limit: a value quoted correctly under the wrong field still verifies.
    billed_to = "Marlowe Dev Trading (SYNTHETIC)"
    assert core.check_quote("dev-001", "counterparty", billed_to, 1, f"Billed to: {billed_to}")["status"] == "verified"
    assert "the billed-to name of `dev-001` claimed as its `counterparty` verifies" in README


def test_readme_states_the_true_test_count():
    out = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q"], cwd=ROOT, capture_output=True, text=True,
                         env={"PYTHONDONTWRITEBYTECODE": "1", "PATH": "/usr/bin:/bin"}, timeout=120)
    collected = int(re.search(r"(\d+) tests? collected", out.stdout).group(1))
    stated = int(re.search(r"`uv run pytest` runs (\d+) tests", README).group(1))
    assert stated == collected


def test_faq_numbers_are_the_repository_numbers():
    """FAQ.md repeats numbers from the README and the evaluation; each is recomputed here (whitespace folded, as the FAQ wraps lines)."""
    faq = " ".join((ROOT / "FAQ.md").read_text(encoding="utf-8").split())
    r, jobs = adversarial_rows(), len(core.list_demo_jobs()["jobs"])
    total = sum(x["n"] for x in r.values())
    fa_pct, fa_n, fa_d = re.fullmatch(r"([\d.]+%) \((\d+)/(\d+)\)", r["exact"]["false_alarm"]).groups()
    inj_caught, inj_n = re.search(r"\((\d+)/(\d+)\)", r["injected"]["detection"]).groups()
    words = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
    stated_tests = int(re.search(r"`uv run pytest` runs (\d+) tests", README).group(1))   # checked against pytest's collection above
    for claim in (f"All {jobs} jobs match DocsDue's expected labels under its own scoring ({jobs}/{jobs})",
                  f"{total} claims generated mechanically",
                  f"A test suite of {stated_tests} tests",
                  f"Of {inj_n} claims built from the adversarial document's injected lines, {inj_caught} were caught. "
                  f"The {int(inj_n) - int(inj_caught)} missed",
                  f"## {fa_pct} of correct claims get flagged",
                  f"Each of those {fa_n} out of {fa_d}",
                  f"{words[len(re.findall(r'^## ', (ROOT / 'FAQ.md').read_text(encoding='utf-8'), re.M))].capitalize()} questions"):
        assert claim in faq, claim
    assert r["wrong_page"]["n"] == r["injected"]["n"] and f"have {words[r['injected']['n']]} claims each" in faq


def test_the_one_sentence_reads_the_same_everywhere():
    assert SENTENCE in README and SENTENCE in DESIGN and SENTENCE in server.mcp.instructions


def test_no_production_word_and_every_local_link_resolves():
    for name, text in (("README.md", README), ("DESIGN.md", DESIGN)):
        assert "production" not in text.lower(), name
        for target in re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", text):
            if not target.startswith("http"):
                assert (ROOT / target).exists(), (name, target)
