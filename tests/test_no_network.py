"""Test 2: with socket connects, sendto, create_connection and DNS lookups patched to fail, all four tools still work.

In process: the tools run through the server's own MCP call path (MCPServer.call_tool), with the data caches cleared first so every file
is read again under the patch. Out of process: the real server runs over stdio with tests/netblock/sitecustomize.py loaded at start-up,
which blocks connections for the whole server process. Controls assert that both blocks really block."""
import asyncio
import socket

import pytest

from docsdue_mcp import core, server

from helpers import CALLS, ROOT, run_session


class NetworkBlocked(OSError):
    pass


def _blocked(*_a, **_k):
    raise NetworkBlocked("network access attempted during a tool call")


@pytest.fixture
def no_network(monkeypatch):
    for name in ("connect", "connect_ex", "sendto"):
        monkeypatch.setattr(socket.socket, name, _blocked)
    for name in ("create_connection", "getaddrinfo", "gethostbyname", "gethostbyname_ex"):
        monkeypatch.setattr(socket, name, _blocked)
    for c in (core._jobs, core._documents, core._template):
        c.cache_clear()
    yield


def test_the_patch_blocks_connections(no_network):
    with pytest.raises(NetworkBlocked):
        socket.create_connection(("example.invalid", 443))
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        with pytest.raises(NetworkBlocked):
            s.connect(("127.0.0.1", 9))
    finally:
        s.close()


def test_all_four_tools_work_with_no_network(no_network):
    async def go():
        return [await server.mcp.call_tool(name, args) for name, args in CALLS]
    results = asyncio.run(go())
    assert len(results) == 4
    for r in results:
        assert not r.is_error, r
        assert r.structured_content["synthetic"] is True and r.structured_content["not_tax_advice"] is True


NETBLOCK = ROOT / "tests" / "netblock"


def test_the_server_process_block_really_blocks():
    import subprocess
    import sys
    code = "import socket\ntry:\n    socket.create_connection(('example.invalid', 443), timeout=1)\nexcept OSError as e:\n    print(type(e).__name__)"
    out = subprocess.run([sys.executable, "-c", code], env={"PYTHONPATH": str(NETBLOCK), "PYTHONDONTWRITEBYTECODE": "1"},
                         capture_output=True, text=True, timeout=60)
    assert out.stdout.strip() == "NetworkBlocked"


def test_all_four_tools_work_over_stdio_in_a_network_blocked_server_process():
    t = run_session(CALLS, extra_path=(NETBLOCK,))
    assert t[-1] == {"transport_faults": []}
    for e in t[2:-1]:
        assert not e["result"].get("isError"), e["result"]
        assert e["result"]["structuredContent"]["synthetic"] is True
