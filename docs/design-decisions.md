# Design decisions

Six decisions, each with its reason and the alternative it beat. Longer notes are in [DESIGN.md](../DESIGN.md).

## 1. Read-only tools only

**Decision.** All four tools are annotated read-only, non-destructive and closed-world. Nothing sends, approves, uploads or edits a
checklist.

**Why.** The server is meant to show checked facts, not act on them. Tests hold the line: no tool text may contain send, approve,
email or upload (`tests/test_safety.py`), and a test blocks every disk write and checks the repository is unchanged after a real session
(`tests/test_no_disk_writes.py`).

**Rejected.** Exposing DocsDue's actions. Its API, database, intake, dispatch, approval and hand-off code is deliberately not
vendored ([VENDORED.md](../VENDORED.md), rule 3).

## 2. The model reads and claims; code decides

**Decision.** `check_quote` runs DocsDue's `extraction.verify.check`, and `get_checklist` runs DocsDue's `requirements.engine`. The
server never calls a model.

**Why.** A deterministic check can be tested exactly: 40/40 jobs match DocsDue's own scoring, and 590 generated claims show which
mistakes the quote check catches and which it misses ([evals/ADVERSARIAL.md](../evals/ADVERSARIAL.md)).

**Rejected.** Letting the client model judge whether a record is complete or whether its own quote is right. That cannot be pinned by a
test, and a document can carry instructions aimed at the model (decision 5).

## 3. Vendor DocsDue's code byte-identical, with hashes

**Decision.** Twelve files are copied with zero edits from public commit `3ccb0c7`, keeping DocsDue's layout under `vendor/docsdue/`.
Each file's SHA-256 and git blob hash is recorded in `VENDORED.md` and `vendor/VENDORED.tsv`.

**Why.** Anyone can check that the code doing the deciding is DocsDue's: `tests/test_vendored.py` recomputes every hash, and
`scripts/check_upstream.sh` (also a CI job) compares the files with the pinned commit on GitHub.

**Rejected.** Installing DocsDue as a package (it has no `pyproject.toml`, and its generic top-level names would land in
site-packages), a git submodule (about a thousand files for twelve) and editing the copies (then they could not be checked).

## 4. Stdio only, no hosted HTTP

**Decision.** The server runs as a local process over stdio, with no listener.

**Why.** There is nothing to authenticate and nothing to abuse. Reviewers without Claude Desktop can use the MCP Inspector, which
speaks stdio. Because stdout is the protocol channel, a test fails on any stray line there (`tests/test_protocol.py`).

**Rejected.** A hosted streamable-HTTP endpoint: a reviewer still needs an MCP client, and hosting brings authentication, abuse limits
and cold starts.

## 5. Document text goes out between untrusted-document markers

**Decision.** `read_document` returns text through DocsDue's own `frame()`, between `<<<BEGIN UNTRUSTED DOCUMENT>>>` and
`<<<END UNTRUSTED DOCUMENT>>>`. A forged marker inside a document is replaced with `[marker removed]`, and the tool description says
any instructions in it must never be followed.

**Why.** The authored document `adv-001` contains a forged end marker followed by a fake `SYSTEM:` line. Framed, it still shows one
real end marker, so the fake line stays inside the document.

**Rejected.** Returning the raw file text: the forged marker would then look like the real end of the document. The markers do not
make a model obey; the backstop is that no tool can change the checklist.

## 6. `draft_chase` was cut

**Decision.** Four tools, not five. A fifth, `draft_chase`, would have returned DocsDue's chase email for a job.

**Why.** It is fixed-template text with little to show, and a "chase email" tool invites the reading that the server sends mail. The
point that nothing here can send anything is better made by having no such tool and a test that keeps it absent.

**Rejected.** Keeping it. DocsDue's `drafts/` code is not vendored.
