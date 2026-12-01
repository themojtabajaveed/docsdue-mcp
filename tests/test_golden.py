"""Golden checklist test: all 40 synthetic jobs through get_checklist, judged by DocsDue's own expected labels and scoring rules.

CAVEAT: the expected labels were written by the same generator that built the jobs, so a match proves this server and DocsDue's engine
are consistent with that generator, not that the checklist is accurate on any real practice's documents.

What it CAN catch: any break between this server and DocsDue's engine - the wrong stage-to-configuration mapping, a dropped or renamed
item, evidence lost in the tool's output shaping, a stale cache serving one job's result for another, or vendored code drifting from
the labels it was built against. What it CANNOT catch: it runs one stage only, so a regression in which a document merely received
(not accepted by a person) completes an item would pass it. That is DocsDue's central safety rule ("receipt is not acceptance"), so the
second test below covers it cheaply: all 40 jobs in all 5 stages, zero false completes, and nothing complete before review."""
import asyncio
import json

from docsdue_mcp import core, server
from docsdue_mcp._paths import DATA
from docsdue_mcp.core import engine, evalset, template  # the vendored DocsDue modules, exactly as the server imports them

DATASET = json.loads((DATA / "checklist_eval" / "dev_v1.json").read_text(encoding="utf-8"))
TEMPLATE = template.builtins()["vat_quarterly"]


def tool(job_id, stage):
    """get_checklist through the server's MCP call path, returning the structured result a client receives."""
    r = asyncio.run(server.mcp.call_tool("get_checklist", {"job_id": job_id, "stage": stage}))
    assert not r.is_error
    return r.structured_content


def judge(job, result):
    """DocsDue's per-item rules from evalset.score(), applied to the tool's output (states and evidence) for one job."""
    valid = {d["id"]: set(d["valid_for"]) for d in job["documents"]}
    got = {i["key"]: i for i in result["items"]}
    problems = []
    for key, truth in job["expected"].items():
        it = got.get(key)
        if it is None:
            problems.append((key, "item missing from result"))
            continue
        pr = it["state"]
        bad_evidence = [e["document"] for e in it["evidence"] if key not in valid.get(e["document"], set())]
        if pr == "complete" and (truth != "present" or bad_evidence):
            problems.append((key, f"false complete (truth {truth}, evidence not valid {bad_evidence})"))
        if truth == "unknown" and pr != "unclear":
            problems.append((key, f"unknown answered as {pr}"))
        if (pr == "missing") != (truth == "missing"):
            problems.append((key, f"missing decision wrong: truth {truth}, predicted {pr}"))
    return problems


def test_docsdue_own_score_on_reviewed_labelled_is_clean():
    s = evalset.score(TEMPLATE, DATASET, "reviewed_labelled")
    assert s["items"] == 249
    assert (len(s["missing_decision_errors"]), s["false_complete"], s["unknown_not_unclear"]) == (0, 0, 0)
    assert (s["missing"]["precision"], s["missing"]["recall"]) == (1.0, 1.0)


def test_all_40_jobs_through_the_tool_match_the_expected_labels():
    jobs = DATASET["jobs"]
    assert len(jobs) == 40
    failing = {}
    for j in jobs:
        out = tool(j["id"], "reviewed_labelled")
        # The tool must return exactly what DocsDue's engine decides for the same input (no reshaping of states or evidence).
        direct = engine.evaluate(TEMPLATE, evalset.build_job(TEMPLATE, j, "reviewed_labelled"))
        assert [(i["key"], i["state"]) for i in out["items"]] == [(i["key"], i["state"]) for i in direct["items"]]
        assert [[e["document"] for e in i["evidence"]] for i in out["items"]] == [[e["document"] for e in i["evidence"]] for i in direct["items"]]
        p = judge(j, out)
        if p:
            failing[j["id"]] = p
    matched = len(jobs) - len(failing)
    assert matched == 40, f"{matched}/40 jobs match: {failing}"


def test_receipt_is_not_acceptance_in_every_stage():
    """All 40 jobs x 5 stages through the tool: no item is ever complete when the label is not 'present' or its evidence is not valid
    for it, and before review nothing is complete at all."""
    false_completes, complete_before_review = [], []
    for stage in core.STAGES:
        assert evalset.score(TEMPLATE, DATASET, stage)["false_complete"] == 0      # DocsDue's own count agrees
        for j in DATASET["jobs"]:
            out = tool(j["id"], stage)
            false_completes += [(stage, j["id"], k, why) for k, why in judge(j, out) if why.startswith("false complete")]
            if stage == "before_review_noisy":
                complete_before_review += [(j["id"], i["key"]) for i in out["items"] if i["state"] == "complete"]
    assert false_completes == []
    assert complete_before_review == []
