"""examples/ask_tools.py runs as a user would run it, from outside the repository, and prints the results the README describes."""
import subprocess
import sys

from helpers import ROOT


def test_example_client_calls_all_four_tools():
    out = subprocess.run([sys.executable, str(ROOT / "examples" / "ask_tools.py")], cwd="/", capture_output=True, text=True,
                         env={"PYTHONDONTWRITEBYTECODE": "1", "PATH": "/usr/bin:/bin"}, timeout=120)
    assert out.returncode == 0, out.stderr[-2000:]
    lines = out.stdout.splitlines()
    assert lines == [
        "tools: check_quote, get_checklist, list_demo_jobs, read_document",
        "list_demo_jobs: 40 jobs, 69 documents, synthetic=True",
        "read_document dev-001: 1 page, untrusted=True, 'Total GBP: 1812.13'",
        "check_quote dev-001 total GBP: 1812.13: verified, flags=[]",
        "check_quote dev-001 total GBP: 1812.31: needs_review, flags=['quote_not_found']",
        "get_checklist job003 (Kestrel Joinery (SYN), reviewed_labelled): sales_invoices=complete, purchase_invoices=unclear, "
        "bank_statements@main_current_account=missing, credit_notes=not_applicable, flat_rate_turnover=not_applicable, "
        "retail_takings=not_applicable",
    ]
