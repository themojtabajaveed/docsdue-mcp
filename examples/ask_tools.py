"""Call each of the four tools once over stdio, the way an MCP client does, and print what comes back.

Run from a clone after `uv sync --locked`:

    uv run python examples/ask_tools.py

It starts this checkout's server (`python -m docsdue_mcp`, with this checkout's src/ on PYTHONPATH) using the MCP SDK's own client,
lists the tools, then calls list_demo_jobs, read_document, check_quote (one true claim and one with a digit changed) and
get_checklist. Nothing is written to disk and no network is used. Exits 1 if any call returns an error."""
import asyncio
import pathlib
import sys

from mcp import ClientSession, StdioServerParameters, stdio_client

ROOT = pathlib.Path(__file__).resolve().parents[1]
SERVER = StdioServerParameters(command=sys.executable, args=["-m", "docsdue_mcp"], cwd="/",
                               env={"PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": str(ROOT / "src")})


async def call(session, name, args):
    res = await session.call_tool(name, args)
    if res.is_error:
        raise SystemExit(f"{name} returned an error: {res.content}")
    return res.structured_content


async def main():
    async with stdio_client(SERVER) as (read, write), ClientSession(read, write) as s:
        await s.initialize()
        tools = await s.list_tools()
        print("tools:", ", ".join(sorted(t.name for t in tools.tools)))

        r = await call(s, "list_demo_jobs", {})
        print(f"list_demo_jobs: {len(r['jobs'])} jobs, {len(r['documents'])} documents, synthetic={r['synthetic']}")

        r = await call(s, "read_document", {"document_id": "dev-001"})
        last = [line for line in r["framed_text"].splitlines() if line.startswith("Total")][0]
        print(f"read_document dev-001: {r['pages']} page, untrusted={r['untrusted']}, '{last}'")

        for total in ("1812.13", "1812.31"):
            r = await call(s, "check_quote", {"document_id": "dev-001", "field": "total", "text": f"GBP: {total}", "page": 1,
                                              "quote": f"Total GBP: {total}"})
            print(f"check_quote dev-001 total GBP: {total}: {r['status']}, flags={r['flags']}")

        r = await call(s, "get_checklist", {"job_id": "job003"})
        print(f"get_checklist job003 ({r['client']}, {r['stage']}): " + ", ".join(f"{i['key']}={i['state']}" for i in r["items"]))


if __name__ == "__main__":
    asyncio.run(main())
