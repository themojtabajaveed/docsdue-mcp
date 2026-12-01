# docsdue-mcp

Work in progress, not published. A small, read-only MCP server that exposes DocsDue's deterministic checklist engine and quote
verifier to an MCP client, on synthetic data only.

In this MCP server the model only reads and claims; deterministic DocsDue code checks every quoted claim and makes every checklist decision.

Stage 1 contains the scaffold, the vendored DocsDue code (see `VENDORED.md`) and the bundled synthetic data. No tools are implemented yet.
