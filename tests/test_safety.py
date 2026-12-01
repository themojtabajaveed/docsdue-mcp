"""Safety snapshot tests: what the server advertises, what it may say, what it may reference, and what it must never return.

1. The advertised tool list (names, titles, descriptions, input and output schemas, annotations) is pinned to tests/snapshots/tools.json.
   Any change to it fails here until the snapshot is regenerated on purpose: DOCSDUE_MCP_UPDATE_SNAPSHOT=1 pytest tests/test_safety.py.
2. No tool name, title or description, and not the server's instructions, contains send, approve, email or upload.
3. The server's code references only the six approved names from DocsDue's extraction/prompt.py.
4. Over stdio, across every tool and every ID, no output carries a manifest label or other answer-key field."""
import ast
import asyncio
import json
import os

from docsdue_mcp import server
from docsdue_mcp._paths import DATA, ROOT

from helpers import run_session

SNAPSHOT = ROOT / "tests" / "snapshots" / "tools.json"
BANNED_WORDS = ("send", "approve", "email", "upload")
APPROVED_PROMPT_NAMES = {"DOC_TYPES", "FIELDS", "BEGIN", "END", "defuse", "frame"}


def advertised():
    tools = asyncio.run(server.mcp.list_tools())
    return sorted((json.loads(t.model_dump_json(by_alias=True, exclude_none=True)) for t in tools), key=lambda t: t["name"])


def test_advertised_tool_list_matches_the_pinned_snapshot():
    now = advertised()
    if os.environ.get("DOCSDUE_MCP_UPDATE_SNAPSHOT") == "1":
        SNAPSHOT.parent.mkdir(exist_ok=True)
        SNAPSHOT.write_text(json.dumps(now, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    pinned = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    assert [t["name"] for t in now] == ["check_quote", "get_checklist", "list_demo_jobs", "read_document"]
    assert now == pinned, "the advertised tools changed; review the change, then regenerate the snapshot on purpose"
    for t in now:
        assert t["annotations"] == {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False}
        props = t["outputSchema"]["properties"]
        assert props["synthetic"]["const"] is True and props["not_tax_advice"]["const"] is True
        assert t["outputSchema"].get("additionalProperties") is False


def test_no_tool_text_mentions_sending_approving_emailing_or_uploading():
    texts = {f"{t['name']}.{k}": t.get(k, "") for t in advertised() for k in ("name", "title", "description")}
    texts["server.instructions"] = server.mcp.instructions
    hits = {where: w for where, text in texts.items() for w in BANNED_WORDS if w in text.lower()}
    assert hits == {}


def _prompt_names_referenced():
    """Every name the server's code takes from extraction.prompt: `from extraction.prompt import X` and attribute use `prompt.X`."""
    names, whole_module = set(), []
    for path in sorted((ROOT / "src" / "docsdue_mcp").glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        aliases = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module == "extraction.prompt":
                names |= {a.name for a in node.names}
            elif isinstance(node, ast.ImportFrom) and node.module == "extraction":
                aliases |= {a.asname or a.name for a in node.names if a.name == "prompt"}
            elif isinstance(node, ast.Import):
                whole_module += [f"{path.name}: import {a.name}" for a in node.names if a.name == "extraction.prompt"]
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in aliases:
                names.add(node.attr)
    return names, whole_module


def test_only_the_six_approved_prompt_names_are_referenced():
    names, whole_module = _prompt_names_referenced()
    assert whole_module == []
    assert names and names <= APPROVED_PROMPT_NAMES, sorted(names - APPROVED_PROMPT_NAMES)


def _answer_key():
    """Keys and values that belong to the answer key, never to a tool result."""
    keys = {"labels", "expected", "truth", "valid_for", "expected_outcome", "category", "label_provenance", "label_changes", "review",
            "issue", "practitioner_decisions", "noisy", "clean"}
    values = set()
    for mpath in (DATA / "eval" / "manifests" / "dev_v1.json", DATA / "authored" / "labels.json"):
        for e in json.loads(mpath.read_text(encoding="utf-8"))["docs"]:
            labels = e.get("labels") or {}                    # some manifest entries (not bundled) carry no labels
            values |= {e["category"], labels.get("issue") or "", labels.get("doc_type") or ""}
    values.discard("")
    return keys, values


def _walk(x, path="$"):
    if isinstance(x, dict):
        for k, v in x.items():
            yield path, k, None
            yield from _walk(v, f"{path}.{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from _walk(v, f"{path}[{i}]")
    else:
        yield path, None, x


def test_no_tool_output_over_stdio_ever_carries_a_label():
    from docsdue_mcp import core
    docs = [d["document_id"] for d in core.list_demo_jobs()["documents"]]
    jobs = [j["job_id"] for j in core.list_demo_jobs()["jobs"]]
    calls = [("list_demo_jobs", {})]
    calls += [("read_document", {"document_id": d}) for d in docs]
    calls += [("check_quote", {"document_id": d, "field": "total", "text": "GBP: 1.00", "page": 1, "quote": "GBP: 1.00"}) for d in docs]
    calls += [("get_checklist", {"job_id": j}) for j in jobs]
    t = run_session(calls)
    assert t[-1] == {"transport_faults": []}
    keys, values = _answer_key()
    leaks, errors = [], []
    for e in t[2:-1]:
        res = e["result"]
        if res.get("isError"):
            errors.append((e["params"]["name"], e["params"]["arguments"].get("document_id")))
            continue
        for path, k, v in _walk(res["structuredContent"]):
            if k in keys or (isinstance(v, str) and v in values):
                leaks.append((e["params"]["name"], path, k or v))
    assert len(t[2:-1]) == 1 + 68 + 68 + 40
    assert sorted(errors) == [("check_quote", "dev-126"), ("read_document", "dev-126")]      # the binary named .txt, refused
    assert leaks == []
