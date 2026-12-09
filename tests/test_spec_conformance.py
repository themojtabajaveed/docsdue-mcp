"""The real server over stdio, checked against the MCP specification, version 2026-07-28, at the level of raw JSON-RPC lines.

test_protocol.py drives the server with the MCP SDK's own client, which hides the wire. These tests write JSON-RPC lines to the
server's stdin and read its stdout directly, so they see exactly what any client would. They check, as the specification states:
server/discover and per-request _meta (basic/versioning, server/discover); resultType, ttlMs and cacheScope on results (basic/index,
server/utilities/caching); the advertised tools against tests/snapshots/tools.json and each structured result against its outputSchema
(server/tools); unknown tool as JSON-RPC error -32602 and invalid arguments as a tool result with isError (server/tools, Error
Handling); -32700 for a line that is not JSON and -32600 for one that is not a request (JSON-RPC 2.0, which MCP adopts); every stdout
line one JSON-RPC message; exit once stdin closes (basic/transports/stdio). The legacy era (an initialize handshake, 2025-11-25) is
checked too, because mcp 2.3.0 serves both.

Not covered: a request whose id is null, boolean or fractional. mcp 2.3.0 drops such an id while parsing and reads the message as a
notification, so the server answers nothing; the raw id never reaches this package."""
import json
import os
import subprocess
import sys
import threading
import time

import jsonschema

from helpers import ROOT

V = "2026-07-28"
META = {"io.modelcontextprotocol/protocolVersion": V, "io.modelcontextprotocol/clientCapabilities": {},
        "io.modelcontextprotocol/clientInfo": {"name": "conformance-test", "version": "0"}}
SNAPSHOT = json.loads((ROOT / "tests" / "snapshots" / "tools.json").read_text(encoding="utf-8"))
CALLS = {
    "list_demo_jobs": {},
    "read_document": {"document_id": "dev-001"},
    "check_quote": {"document_id": "dev-001", "field": "total", "text": "GBP: 1812.13", "page": 1, "quote": "Total GBP: 1812.13"},
    "get_checklist": {"job_id": "job003"},
}


def request(i, method, params=None, meta=True):
    params = dict(params or {})
    if meta:
        params["_meta"] = META
    return json.dumps({"jsonrpc": "2.0", "id": i, "method": method, "params": params})


def exchange(lines, expect):
    """Write each line to a fresh server, read until `expect` replies arrive, then close stdin as a client shuts down (stdio, Shutdown)."""
    env = {"PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": str(ROOT / "src"), "PATH": os.environ.get("PATH", "/usr/bin:/bin")}
    p = subprocess.Popen([sys.executable, "-m", "docsdue_mcp"], cwd="/", env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True, encoding="utf-8")
    out = []
    reader = threading.Thread(target=lambda: out.extend(p.stdout), daemon=True)
    reader.start()
    try:
        for line in lines:
            p.stdin.write(line + "\n")
            p.stdin.flush()
        deadline = time.monotonic() + 60
        while len(out) < expect and time.monotonic() < deadline and p.poll() is None:
            time.sleep(0.02)
        p.stdin.close()
        closed = time.monotonic()
        p.wait(timeout=10)
        exit_after = time.monotonic() - closed
    finally:
        if p.poll() is None:
            p.kill()
    reader.join(timeout=5)
    err = p.stderr.read()
    assert p.returncode == 0 and exit_after < 5, (p.returncode, exit_after, err[-2000:])
    assert "Traceback" not in err and not any("Traceback" in line for line in out), err[-2000:]
    msgs = [json.loads(line) for line in out]                                   # every stdout line is one JSON message
    assert len(msgs) == expect, msgs
    for m in msgs:
        assert m["jsonrpc"] == "2.0" and ("result" in m) != ("error" in m), m
        if "error" in m:
            assert isinstance(m["error"]["code"], int) and isinstance(m["error"]["message"], str), m
    return msgs


def by_id(msgs):
    return {m["id"]: m for m in msgs if m.get("id") is not None}


def test_modern_discover_list_and_every_tool_follow_the_spec():
    lines = [request(1, "server/discover"), request(2, "tools/list"), request(3, "tools/list")]
    lines += [request(10 + i, "tools/call", {"name": n, "arguments": a}) for i, (n, a) in enumerate(CALLS.items())]
    r = by_id(exchange(lines, expect=len(lines)))

    d = r[1]["result"]
    assert d["resultType"] == "complete" and V in d["supportedVersions"] and "tools" in d["capabilities"]
    assert d["_meta"]["io.modelcontextprotocol/serverInfo"]["name"] == "docsdue" and "never tax judgement" in d["instructions"]
    for res in (d, r[2]["result"]):                                             # CacheableResult: both hints required, ttlMs >= 0
        assert res["ttlMs"] >= 0 and res["cacheScope"] in ("public", "private")

    tools = r[2]["result"]["tools"]
    assert tools == r[3]["result"]["tools"]                                     # deterministic order across requests
    assert sorted(tools, key=lambda t: t["name"]) == SNAPSHOT                   # the wire carries exactly the pinned snapshot

    schemas = {t["name"]: t["outputSchema"] for t in SNAPSHOT}
    for i, name in enumerate(CALLS):
        res = r[10 + i]["result"]
        assert res["resultType"] == "complete" and res["isError"] is False, (name, res)
        jsonschema.Draft202012Validator(schemas[name]).validate(res["structuredContent"])
        assert json.loads(res["content"][0]["text"]) == res["structuredContent"]  # structured result mirrored as text, as advised
        assert res["structuredContent"]["synthetic"] is True and res["structuredContent"]["not_tax_advice"] is True


def test_error_paths_are_json_rpc_errors_or_tool_errors_as_the_spec_assigns_them():
    lines = [
        request(1, "tools/call", {"name": "no_such_tool", "arguments": {}}),                          # protocol error
        request(2, "tools/call", {"name": "read_document", "arguments": {}}),                         # tool execution errors
        request(3, "tools/call", {"name": "check_quote", "arguments": {**CALLS["check_quote"], "page": "one"}}),
        request(4, "tools/call", {"name": "get_checklist", "arguments": {"job_id": "job003", "stage": "bogus"}}),
        request(5, "tools/call", {"name": "read_document", "arguments": {"document_id": "../../etc/passwd"}}),
        request(6, "tools/call", {"arguments": {}}),                                                  # fails the CallToolRequest schema
        request(7, "no/such_method"),
        request(8, "tools/list", meta=False),                                                         # required _meta missing
        json.dumps({"jsonrpc": "2.0", "id": 9, "method": "tools/list", "params": {"_meta": {
            "io.modelcontextprotocol/protocolVersion": "1900-01-01", "io.modelcontextprotocol/clientCapabilities": {}}}}),
        "{this is not json",                                                                          # parse error, id unreadable
        json.dumps({"jsonrpc": "2.0", "id": 11}),                                                     # not a request, id readable
        json.dumps({"jsonrpc": "1.0", "id": 12, "method": "tools/list", "params": {"_meta": META}}),
        json.dumps([json.loads(request(13, "tools/list"))]),                                          # batch: not part of MCP
        json.dumps({"jsonrpc": "2.0", "method": "notifications/cancelled", "params": {"requestId": 99}}),  # no reply to notifications
        request(14, "tools/list"),                                                                    # and the server still serves
    ]
    msgs = exchange(lines, expect=14)
    r = by_id(msgs)
    null_id = [m for m in msgs if m.get("id") is None]

    assert r[1]["error"] == {"code": -32602, "message": "Unknown tool: no_such_tool"}
    for i in (2, 3, 4, 5):
        res = r[i]["result"]
        assert res["isError"] is True and res["resultType"] == "complete" and "structuredContent" not in res, res
    assert "document_id" in r[2]["result"]["content"][0]["text"] and "page" in r[3]["result"]["content"][0]["text"]
    assert "unknown document_id" in r[5]["result"]["content"][0]["text"]
    assert r[6]["error"]["code"] == -32602 and r[7]["error"]["code"] == -32601 and r[8]["error"]["code"] == -32602
    assert r[9]["error"]["code"] == -32022 and r[9]["error"]["data"] == {"supported": [V], "requested": "1900-01-01"}
    assert r[11]["error"] == {"code": -32600, "message": "Invalid Request"}
    assert r[12]["error"] == {"code": -32600, "message": "Invalid Request"}
    assert [m["error"] for m in null_id] == [{"code": -32700, "message": "Parse error"}, {"code": -32600, "message": "Invalid Request"}]
    assert [t["name"] for t in r[14]["result"]["tools"]] == list(CALLS)


def test_legacy_initialize_era_also_reports_an_unknown_tool_as_a_protocol_error():
    lines = [
        "{malformed before the handshake",
        json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
            "protocolVersion": "2025-11-25", "capabilities": {}, "clientInfo": {"name": "conformance-test", "version": "0"}}}),
        json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}),
        request(2, "tools/list", meta=False),
        request(3, "tools/call", {"name": "list_demo_jobs", "arguments": {}}, meta=False),
        request(4, "tools/call", {"name": "no_such_tool", "arguments": {}}, meta=False),
    ]
    msgs = exchange(lines, expect=5)
    r = by_id(msgs)
    assert [m["error"]["code"] for m in msgs if m.get("id") is None] == [-32700]
    assert r[1]["result"]["protocolVersion"] == "2025-11-25" and r[1]["result"]["serverInfo"]["name"] == "docsdue"
    assert sorted(r[2]["result"]["tools"], key=lambda t: t["name"]) == SNAPSHOT
    assert r[3]["result"]["isError"] is False and r[3]["result"]["structuredContent"]["synthetic"] is True
    assert r[4]["error"] == {"code": -32602, "message": "Unknown tool: no_such_tool"}
