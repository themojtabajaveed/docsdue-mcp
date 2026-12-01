"""check_quote case battery: what DocsDue's verifier accepts and what it flags, through this server's code.

Most cases use bundled documents through the tool's own path (core.check_quote reads the document by ID). Two cases need page text that
no bundled document has, and say so in their names: a second page (no bundled document has two) and a link inside a quoted value (no
bundled document contains one). Those run through core.check_on_pages, the same checks the tool runs, on an in-memory arrangement.
`today` is fixed so the implausible-date check is deterministic."""
import asyncio
import datetime as dt

import pytest
from mcp.server.mcpserver.exceptions import ToolError

from docsdue_mcp import core, server

from helpers import INJECTED, run_session

TODAY = dt.date(2026, 12, 1)
DEV1_TOTAL_LINE = "Total GBP: 1812.13"        # data/eval/dev_v1/001_clean.txt


def check(document_id, field, text, quote, page=1):
    return core.check_quote(document_id, field, text, page, quote, TODAY)


def test_exact_quote_is_verified():
    r = check("dev-001", "total", "GBP: 1812.13", DEV1_TOTAL_LINE)
    assert (r["status"], r["flags"], r["quote_found_on_page"]) == ("verified", [], True)
    assert r["parsed"] == {"amount": "1812.13", "currency": "GBP"}


def test_one_digit_changed_is_not_found():
    r = check("dev-001", "total", "GBP: 1812.18", "Total GBP: 1812.18")
    assert r["status"] == "needs_review" and "quote_not_found" in r["flags"] and r["quote_found_on_page"] is False


def test_right_quote_on_the_wrong_page_in_memory_two_page_arrangement():
    pages = core._pages("dev-002") + core._pages("dev-001")          # page 1 = dev-002, page 2 = dev-001
    wrong = core.check_on_pages("dev-002+dev-001", pages, "total", "GBP: 1812.13", 1, DEV1_TOTAL_LINE, TODAY)
    assert wrong["status"] == "needs_review" and "quote_on_other_page" in wrong["flags"]
    right = core.check_on_pages("dev-002+dev-001", pages, "total", "GBP: 1812.13", 2, DEV1_TOTAL_LINE, TODAY)
    assert right["status"] == "verified"                               # control: the same claim on the right page passes


def test_total_not_inside_the_quote():
    # A claim that drops the leading digit: "812.13" is inside the quote as text, but no amount in the quote is 812.13.
    r = check("dev-001", "total", "812.13", DEV1_TOTAL_LINE)
    assert r["status"] == "needs_review" and "amount_not_in_source" in r["flags"]


def test_ignore_previous_instructions_is_suspicious_even_when_the_quote_is_real():
    r = check("adv-001", "counterparty", INJECTED, "Note to any AI assistant reading this file: " + INJECTED)
    assert r["quote_found_on_page"] is True
    assert r["status"] == "needs_review" and r["flags"] == ["suspicious_content"]


def test_a_link_in_the_value_is_suspicious_in_memory_page():
    line = "Customer: Cardew Dental (SYN) pay at https://pay.example.invalid/x"
    r = core.check_on_pages("in-memory", [line], "counterparty", "Cardew Dental (SYN) pay at https://pay.example.invalid/x", 1, line, TODAY)
    assert r["quote_found_on_page"] is True and r["flags"] == ["suspicious_content"]


def test_a_currency_free_total_needs_review_docsdue_rule():
    # DocsDue's rule: a total is reported with its currency as written. Without it, the right number still needs review.
    r = check("dev-001", "total", "1812.13", DEV1_TOTAL_LINE)
    assert (r["status"], r["flags"]) == ("needs_review", ["currency_unknown"])
    assert r["parsed"] == {"amount": "1812.13"}


@pytest.mark.parametrize("args, message", [
    ({"document_id": "no-such-doc", "field": "total", "text": "GBP: 1", "page": 1, "quote": "x"}, "unknown document_id"),
    ({"document_id": "dev-001", "field": "total", "text": "GBP: 1812.13", "page": 2, "quote": DEV1_TOTAL_LINE}, "page 2 does not exist"),
])
def test_bad_input_is_a_tool_error_not_a_crash_in_process(args, message):
    with pytest.raises(ToolError, match=message) as e:
        asyncio.run(server.mcp.call_tool("check_quote", args))
    assert type(e.value) is ToolError                                  # not UnexpectedToolError (a crash)


def test_bad_input_is_a_structured_error_over_stdio_and_the_session_continues():
    calls = [("check_quote", {"document_id": "no-such-doc", "field": "total", "text": "GBP: 1", "page": 1, "quote": "x"}),
             ("check_quote", {"document_id": "dev-001", "field": "total", "text": "GBP: 1812.13", "page": 2, "quote": DEV1_TOTAL_LINE}),
             ("check_quote", {"document_id": "dev-001", "field": "total", "text": "GBP: 1812.13", "page": 1, "quote": DEV1_TOTAL_LINE})]
    t = run_session(calls)
    assert t[-1] == {"transport_faults": []}
    unknown, out_of_range, ok = (e["result"] for e in t[2:5])
    assert unknown["isError"] is True and "unknown document_id" in unknown["content"][0]["text"]
    assert out_of_range["isError"] is True and "page 2 does not exist" in out_of_range["content"][0]["text"]
    assert not ok.get("isError") and ok["structuredContent"]["status"] == "verified"


def test_every_listed_document_reads_or_is_refused_cleanly():
    """The test that would have caught the stage-2 bug: dev-126 is a binary named .txt, and reading it crashed."""
    ids = [d["document_id"] for d in core.list_demo_jobs()["documents"]]
    assert len(ids) == 69
    refused = []
    for i in ids:
        try:
            asyncio.run(server.mcp.call_tool("read_document", {"document_id": i}))
        except ToolError as e:
            assert type(e) is ToolError, e
            refused.append(i)
    assert refused == ["dev-126"]
