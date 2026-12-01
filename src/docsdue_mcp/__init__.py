"""docsdue-mcp: a read-only MCP server over DocsDue's deterministic checklist engine and quote verifier, on synthetic data only.

North star: in this MCP server the model only reads and claims; deterministic DocsDue code checks every quoted claim and makes every
checklist decision. Four read-only tools over stdio: list_demo_jobs, read_document, check_quote, get_checklist (see server.py)."""
__version__ = "0.1.0.dev0"
