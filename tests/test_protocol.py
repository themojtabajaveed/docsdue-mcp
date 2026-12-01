"""Test 1: the real server over stdio, driven by the MCP SDK's own client. Initialise, list the tools, call each of the four once.

The server is started from "/", not the repository, so this also proves it finds vendor/ and data/ from its own location, and that
stdout carries nothing but protocol messages (any stray output would break the session). Set DOCSDUE_MCP_TRANSCRIPT=<path> to save the
transcript as JSON."""
import json
import os

from helpers import CALLS, run_session, structured

EXPECTED_TOOLS = {"list_demo_jobs", "read_document", "check_quote", "get_checklist"}


def test_stdio_session_initialise_list_and_call_every_tool():
    t = run_session()
    if os.environ.get("DOCSDUE_MCP_TRANSCRIPT"):
        with open(os.environ["DOCSDUE_MCP_TRANSCRIPT"], "w", encoding="utf-8") as f:
            json.dump(t, f, indent=1)

    init = t[0]["result"]
    assert init["serverInfo"]["name"] == "docsdue"
    assert "never tax judgement" in init["instructions"] and "untrusted data" in init["instructions"]

    tools = {x["name"]: x for x in t[1]["result"]["tools"]}
    assert set(tools) == EXPECTED_TOOLS
    for x in tools.values():
        a = x["annotations"]
        assert a["readOnlyHint"] is True and a["destructiveHint"] is False and a["openWorldHint"] is False
        assert "tax" in x["description"]

    calls = {e["params"]["name"]: e for e in t[2:]}
    assert set(calls) == {name for name, _ in CALLS}
    for e in calls.values():
        assert not e["result"].get("isError"), e["result"]
        out = structured(e)
        assert out["synthetic"] is True and out["not_tax_advice"] is True

    assert len(structured(calls["list_demo_jobs"])["jobs"]) == 40
    doc = structured(calls["read_document"])
    assert doc["untrusted"] is True and "[marker removed]" in doc["framed_text"]
    q = structured(calls["check_quote"])
    assert q["status"] == "needs_review" and q["quote_found_on_page"] is True and "suspicious_content" in q["flags"]
    c = structured(calls["get_checklist"])
    assert c["summary"] == {"complete": 0, "missing": 3, "unclear": 0, "not_applicable": 3, "waived": 0}
