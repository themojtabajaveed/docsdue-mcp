# Design notes

**In this MCP server the model only reads and claims; deterministic DocsDue code checks every quoted claim and makes every checklist decision.**

Every choice below follows from that sentence: keep the deterministic part exactly DocsDue's, keep the surface small, keep the model on
the reading side.

## Reusing DocsDue: vendor twelve files, do not install or submodule

- **Installing DocsDue as a package** lost because DocsDue is not packaged (no `pyproject.toml`), and packaging it would install its
  generic top-level names (`api`, `mdb`, `public`, `requirements`) into site-packages, along with its database and intake code that this
  server must never import.
- **A git submodule** would pin a commit without edits, but it brings all of DocsDue (about a thousand files, including the API and
  database code), makes `git clone --recursive` mandatory and complicates every client's setup, for twelve files of pure code.
- **Editing vendored files** (for example, making one absolute import relative, or cutting the unused model prompt from
  `prompt.py`) lost to one rule: vendored files are never edited. Keeping DocsDue's own package layout under `vendor/docsdue/` and
  putting that folder on `sys.path` makes the absolute imports work unchanged, so all twelve files match the public commit byte for
  byte, and anyone can check that against GitHub.
- What vendoring costs: upstream fixes do not flow in. That is the point for a verifier. `scripts/check_upstream.sh` reports drift;
  taking a change means re-vendoring from a new pinned commit, on purpose.

## Transport: stdio only, no hosted HTTP

A hosted streamable-HTTP endpoint looks friendlier, but a reviewer still needs an MCP client to use it, and hosting brings
authentication, abuse limits and cold starts. Over stdio the server is a local process with no listener, so there is nothing to
authenticate. Reviewers without Claude Desktop can use the MCP Inspector, which speaks stdio. A remote version is a separate project.

## Four tools, not five

A fifth tool, `draft_chase`, would have returned DocsDue's chase email for a job. It lost: it is fixed-template text with little to
show, and a "chase email" tool invites the reading that the server sends mail. Its one lesson, that nothing here can send anything,
is better made by the absence of any such tool and a test that keeps it absent. `list_demo_jobs` stays for discovery and
`read_document` stays because `check_quote` needs something to quote. Documents are a tool rather than an MCP resource because MCP
leaves resources to the client application: in Claude Desktop the user attaches them, while the model can call a tool itself.

## Smaller decisions

- **Typed, strict outputs.** Every tool's output model forbids extra keys, so a manifest label cannot slip into a result unnoticed;
  `synthetic` and `not_tax_advice` are schema constants.
- **No answer key in outputs.** Manifest labels and categories (`wrong_client`, `ocr_noise`, ...) are never returned, so a client
  model reading a document cannot read the answer instead.
- **A `stage` argument on `get_checklist`.** DocsDue's five evaluation stages make "receipt is not acceptance" visible: the same job
  before and after review.
- **Two authored documents.** None of DocsDue's text documents contains a prompt injection or has a second page, so `adv-001` (an
  injection attempt) and `syn-002` (an ordinary two-page invoice) were written for this repository, marked synthetic and authored in
  their names and text, and recorded in `VENDORED.md`.
- **Publish the misses.** The adversarial evaluation lists every bad claim it verified. A number without its misses invites the
  wrong conclusion.
