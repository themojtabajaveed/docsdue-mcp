"""docsdue-mcp: a read-only MCP server over DocsDue's deterministic checklist engine and quote verifier, on synthetic data only.

North star: in this MCP server the model only reads and claims; deterministic DocsDue code checks every quoted claim and makes every
checklist decision. No tools are implemented yet (stage 1 is the scaffold and the vendored code)."""
__version__ = "0.1.0.dev0"
