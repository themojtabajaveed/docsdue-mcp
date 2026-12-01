"""Test 2: with every way of opening a network connection patched to fail, all four tools still work.

The tools run in-process through the server's own MCP call path (MCPServer.call_tool), with the data caches cleared first so every file
is read again under the patch. A control asserts that the patch really blocks connections."""
import asyncio
import socket

import pytest

from docsdue_mcp import core, server

from helpers import CALLS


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
