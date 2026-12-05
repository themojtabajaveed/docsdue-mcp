# FAQ

Six questions an interviewer is likely to ask, with honest answers.

## What does it do, in one breath?

It is a small local MCP server. A model in Claude Desktop (or any MCP client) can list synthetic VAT-quarter jobs, read synthetic
documents, have a claimed value checked against the document, and get the checklist for a job. The model only reads and claims; the
quote check and every checklist decision come from DocsDue's own deterministic code, copied byte-identical.

## How do you know it works?

On synthetic data only, three ways. All 40 jobs match DocsDue's expected labels under its own scoring (40/40). Those labels come
from the same generator that built the jobs, so this shows consistency, not accuracy. 590 claims generated mechanically from the
documents test the quote check ([evals/ADVERSARIAL.md](evals/ADVERSARIAL.md)), and every miss is listed. A test suite of 39 tests
covers the real server over stdio, no network, no disk writes, the published tool schemas, and that the README's own numbers match
what the repository produces.

## What about prompt injection?

The quote check catches shapes, not intent: a link, an address of the form name@domain, or "ignore previous instructions" gets
flagged. Of 4 claims built from the adversarial document's injected lines, 2 were caught. The 2 missed come from a fake `SYSTEM:` line
written as a plain sentence; it really is on the page, so a claim that copies it verifies. That is not a disaster because no tool can change the
checklist, and DocsDue's engine counts a document only once a person (or the practice's automatic-acceptance rule) accepts it.

## 13.2% of correct claims get flagged. Isn't that bad?

Each of those 31 out of 234 comes from a DocsDue rule that deliberately sends an unclear document to a person instead of guessing: a
total with no currency, a two-digit year, a date that reads two ways, or a value that cannot be parsed. The claim was copied
correctly; the document itself is ambiguous. For a tool that tells an accountant what is missing, asking is cheaper than guessing.

## What bug did the tests actually catch?

A real one: `dev-126` is a binary file named `.txt`, and `read_document` and `check_quote` crashed on it with a
`UnicodeDecodeError`. They now apply DocsDue's own text rule and return a clean, structured refusal. Planting deliberate defects
(negative controls) also exposed three holes in the tests themselves: tests importing a different installed copy of the package, stray
output on the protocol channel going unnoticed, and an answer-key label hidden inside a longer string passing the label check.
Each hole was closed.

## What does it not prove?

Anything about real documents: every number comes from synthetic data, and the sample is small (the wrong-page and injected classes
have four claims each). It covers one checklist template (`vat_quarterly`) and text documents only. It runs locally over stdio; CI
covers macOS and Linux on Python 3.12, and Windows is untested.
