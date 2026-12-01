"""Test 3: the server never writes to disk.

(a) In-process: every file-writing entry point (open in a writing mode, os.open with a write or create flag, and os calls that create,
    move or delete) is patched to fail, the data caches are cleared, and all four tools run through MCPServer.call_tool. A control
    asserts that the guard really blocks a write.
(b) Out of process: a snapshot of every file in the repository (path, size, modification time) is taken, a real stdio session calls
    all four tools with the server started from "/", and the snapshot is compared. __pycache__ is excluded: bytecode caching is
    Python's own behaviour, and the session is started with PYTHONDONTWRITEBYTECODE=1 anyway."""
import asyncio
import builtins
import io
import os
import sys

import pytest

from docsdue_mcp import core, server

from helpers import CALLS, ROOT, run_session

WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC


class DiskWriteBlocked(OSError):
    pass


@pytest.fixture
def no_writes(monkeypatch):
    real_open, real_os_open = builtins.open, os.open

    def guarded_open(file, mode="r", *a, **k):
        if any(c in mode for c in "wax+"):
            raise DiskWriteBlocked(f"write attempted: {file!r} mode {mode!r}")
        return real_open(file, mode, *a, **k)

    def guarded_os_open(path, flags, *a, **k):
        if flags & WRITE_FLAGS:
            raise DiskWriteBlocked(f"write attempted: os.open({path!r})")
        return real_os_open(path, flags, *a, **k)

    def blocked(*a, **_k):
        raise DiskWriteBlocked(f"filesystem change attempted: {a!r}")

    monkeypatch.setattr(builtins, "open", guarded_open)
    monkeypatch.setattr(io, "open", guarded_open)
    monkeypatch.setattr(os, "open", guarded_os_open)
    for name in ("mkdir", "makedirs", "remove", "unlink", "rmdir", "rename", "replace", "symlink", "link", "truncate"):
        monkeypatch.setattr(os, name, blocked)
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    for c in (core._jobs, core._documents, core._template):
        c.cache_clear()
    yield


def test_the_guard_blocks_writes(tmp_path, no_writes):      # tmp_path first: pytest creates it before the guard is on
    with pytest.raises(DiskWriteBlocked):
        open(tmp_path / "x.txt", "w")
    with pytest.raises(DiskWriteBlocked):
        (tmp_path / "y.txt").write_text("x")
    with pytest.raises(DiskWriteBlocked):
        os.mkdir(tmp_path / "z")


def test_all_four_tools_write_nothing_in_process(no_writes):
    async def go():
        return [await server.mcp.call_tool(name, args) for name, args in CALLS]
    for r in asyncio.run(go()):
        assert not r.is_error, r


def _snapshot():
    snap = {}
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in (".git", ".venv", "__pycache__", ".pytest_cache")]
        for f in filenames:
            p = os.path.join(dirpath, f)
            st = os.stat(p)
            snap[os.path.relpath(p, ROOT)] = (st.st_size, st.st_mtime_ns)
    return snap


def test_a_stdio_session_leaves_the_repository_unchanged():
    before = _snapshot()
    t = run_session()
    assert len(t) == 2 + len(CALLS) + 1 and t[-1] == {"transport_faults": []}
    after = _snapshot()
    added = sorted(set(after) - set(before))
    removed = sorted(set(before) - set(after))
    changed = sorted(p for p in set(before) & set(after) if before[p] != after[p])
    assert (added, removed, changed) == ([], [], []), (added, removed, changed)
