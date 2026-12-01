# Vendored DocsDue code

This server reuses a small, pure part of DocsDue: the checklist decision engine and the quote verifier. Twelve files are copied
**byte-identical, with zero edits**, keeping DocsDue's own package layout under `vendor/docsdue/`. The server puts that folder on
`sys.path`, resolved from its own location, so DocsDue's absolute imports (for example `from extraction.prompt import DOC_TYPES` in
`requirements/template.py`) work unchanged.

- Source repository: https://github.com/themojtabajaveed/docsdue-missing-docs-agent
- Pinned public commit: [`3ccb0c7f48c74b537269cae3c94c8566a635fb9c`](https://github.com/themojtabajaveed/docsdue-missing-docs-agent/tree/3ccb0c7f48c74b537269cae3c94c8566a635fb9c)
- Licence: MIT, the same text as this repository's `LICENSE`.
- Machine-readable list: `vendor/VENDORED.tsv`. `scripts/check_upstream.sh` recomputes every hash and compares it with the pinned commit.

## Files

| Vendored path | Upstream path at the pinned commit | Git blob (SHA-1) | SHA-256 | Bytes |
|---|---|---|---|---|
| `vendor/docsdue/requirements/__init__.py` | [`src/requirements/__init__.py`](https://github.com/themojtabajaveed/docsdue-missing-docs-agent/blob/3ccb0c7f48c74b537269cae3c94c8566a635fb9c/src/requirements/__init__.py) | `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | 0 |
| `vendor/docsdue/requirements/engine.py` | [`src/requirements/engine.py`](https://github.com/themojtabajaveed/docsdue-missing-docs-agent/blob/3ccb0c7f48c74b537269cae3c94c8566a635fb9c/src/requirements/engine.py) | `cf752a9261463c5eb7f20f4b427a6f6d5a6ef958` | `d0cf56454bef785fb56983c26e02e8cc145293c3639a2620fbfda5a4ee345856` | 26452 |
| `vendor/docsdue/requirements/periods.py` | [`src/requirements/periods.py`](https://github.com/themojtabajaveed/docsdue-missing-docs-agent/blob/3ccb0c7f48c74b537269cae3c94c8566a635fb9c/src/requirements/periods.py) | `8cc77492b970940c35953014f5cf6dfcc41d7d39` | `b8635025289b26dad368c2549eb93fdc9fe1285bb82387186b31b8f88ffcb682` | 4784 |
| `vendor/docsdue/requirements/names.py` | [`src/requirements/names.py`](https://github.com/themojtabajaveed/docsdue-missing-docs-agent/blob/3ccb0c7f48c74b537269cae3c94c8566a635fb9c/src/requirements/names.py) | `ef8d0703d616c9cdfff5933a2ce97f4c831bb0d4` | `e895167b6a4387b5e114bc457f4461f60d31a13e7309e1828e911b1f08bfeefb` | 840 |
| `vendor/docsdue/requirements/template.py` | [`src/requirements/template.py`](https://github.com/themojtabajaveed/docsdue-missing-docs-agent/blob/3ccb0c7f48c74b537269cae3c94c8566a635fb9c/src/requirements/template.py) | `a963e20a9a3733aad753459be55a793762a93f4c` | `dd75f7dec762ff14047a9098715c1a3cd01dd5a505fceeaaadbff93d593285a4` | 10890 |
| `vendor/docsdue/requirements/evalset.py` | [`src/requirements/evalset.py`](https://github.com/themojtabajaveed/docsdue-missing-docs-agent/blob/3ccb0c7f48c74b537269cae3c94c8566a635fb9c/src/requirements/evalset.py) | `70b8307788d181191c2463bec4405b225040cbb7` | `4c74fc2084b4c619201fe1622b141dcda563dea70c88c30fa4307159149da503` | 14463 |
| `vendor/docsdue/requirements/templates/vat_quarterly.yaml` | [`src/requirements/templates/vat_quarterly.yaml`](https://github.com/themojtabajaveed/docsdue-missing-docs-agent/blob/3ccb0c7f48c74b537269cae3c94c8566a635fb9c/src/requirements/templates/vat_quarterly.yaml) | `39986e8097a76fe88f13acd47fcad137dbbe6123` | `5906e8c30b8028ece0380240ebe663f274018287c5b3edd2db34c14411beabfb` | 3529 |
| `vendor/docsdue/extraction/__init__.py` | [`src/extraction/__init__.py`](https://github.com/themojtabajaveed/docsdue-missing-docs-agent/blob/3ccb0c7f48c74b537269cae3c94c8566a635fb9c/src/extraction/__init__.py) | `f28e5bfd8589bdf939244ef8f05bec6f70cdead3` | `479347b9cb8c246a71c5181421793a98d925bbc80a1105fa3a857b51d428b087` | 362 |
| `vendor/docsdue/extraction/prompt.py` | [`src/extraction/prompt.py`](https://github.com/themojtabajaveed/docsdue-missing-docs-agent/blob/3ccb0c7f48c74b537269cae3c94c8566a635fb9c/src/extraction/prompt.py) | `8307ef9aeacfdf0536aaa2dcb941aa81ae53c059` | `85ec2137e7c8ce8bba2e429673d6d89b229206b6d7fc39be85c9d3c238e06e03` | 3195 |
| `vendor/docsdue/extraction/schema.py` | [`src/extraction/schema.py`](https://github.com/themojtabajaveed/docsdue-missing-docs-agent/blob/3ccb0c7f48c74b537269cae3c94c8566a635fb9c/src/extraction/schema.py) | `97a97e4bb5c9639ab71f42cd3ff1e54dd0e215b0` | `55cfcb618afc70c41348ed1369e8d0f8e54ed50a3152b034085695118d570ed2` | 3634 |
| `vendor/docsdue/extraction/normalise.py` | [`src/extraction/normalise.py`](https://github.com/themojtabajaveed/docsdue-missing-docs-agent/blob/3ccb0c7f48c74b537269cae3c94c8566a635fb9c/src/extraction/normalise.py) | `903b348284b4cad4b7ae0ed28cc2a96b4ff35ad5` | `aced378f3ecf20fe8d4e8adf33a05813435148aa58ffb7d9f2bee2245adc51ac` | 9704 |
| `vendor/docsdue/extraction/verify.py` | [`src/extraction/verify.py`](https://github.com/themojtabajaveed/docsdue-missing-docs-agent/blob/3ccb0c7f48c74b537269cae3c94c8566a635fb9c/src/extraction/verify.py) | `d501130b42a196d25ff5f16adc40d48317e4fb1f` | `0f72314c102e6a8a16d4f8a20e15b49820c241e0274bda63f414ec30649e7b94` | 5045 |

Check any row against GitHub without downloading the file: `git ls-tree 3ccb0c7f48c74b537269cae3c94c8566a635fb9c <upstream path>` in a clone of the source repository
prints the same blob hash.

## Rules for these files

1. **Never edited.** A change upstream is taken by re-vendoring from a new pinned commit and updating this file and `VENDORED.tsv`,
   never by editing in place.
2. **Pure code only.** Importing `requirements.engine`, `requirements.evalset` and `extraction.verify` loads exactly these 11 Python
   modules, the standard library and PyYAML. Nothing here opens a database, a network connection or a model provider.
3. **Not vendored on purpose:** DocsDue's API, database, intake, sandbox, model providers, dispatch, approval and hand-off code;
   `drafts/` (the chase-draft tool was cut from this project); and the two other built-in templates, `sole_trader_sa.yaml` and
   `ltd_year_end.yaml`. `template.builtins()` loads every `*.yaml` in `requirements/templates/`, so here it returns
   `vat_quarterly` only, the one template DocsDue supports for its pilot.

## What the server uses

From `extraction/prompt.py` the server references only these names, and `tests/test_safety.py` enforces it:
`DOC_TYPES`, `FIELDS`, `BEGIN`, `END`, `defuse`, `frame`.

`SYSTEM`, `PROMPT_SHA256`, `PROMPT_VERSION` and `SCHEMA_VERSION` in that file are intentionally unused. `SYSTEM` is the instruction
DocsDue sends to a model when it extracts a document; this server never calls a model, and the client (for example Claude Desktop) is
the model. The file is kept whole because rule 1 (never edited) is worth more than removing about 30 lines of unused text.

From `requirements/evalset.py` the server uses `build_job()` and the tests also use `score()`, so checklist results are computed by
DocsDue's own conversion and scoring code, not by a rewrite. `run()` and `main()` in that file write report files and are never called;
`tests/test_no_disk_writes.py` enforces that nothing is written to disk.

## Vendored data

The bundled synthetic data follows the same rules: copied byte-identical from the pinned commit, never edited, every file listed with its
git blob hash and SHA-256 in `data/DATA.tsv` and checked by `scripts/check_upstream.sh`. The labels for the 67 text documents come from
DocsDue's extraction manifest, bundled whole so that its hash can be checked:

| Bundled path | Upstream path at the pinned commit | Git blob (SHA-1) | SHA-256 | Bytes |
|---|---|---|---|---|
| `data/eval/manifests/dev_v1.json` | [`data/eval/manifests/dev_v1.json`](https://github.com/themojtabajaveed/docsdue-missing-docs-agent/blob/3ccb0c7f48c74b537269cae3c94c8566a635fb9c/data/eval/manifests/dev_v1.json) | `42bb766e73b4b95586726601178e700a10423a95` | `aa0848c9c999d1e23ce057c88fe5079304cc967ffc3837cd738ff35dafe1434b` | 85095 |

The manifest has 126 entries; the server uses only the 67 whose file is bundled. See `data/README.md` for the full data list.

## Authored files (not from DocsDue)

Two files were written for this repository, each marked synthetic and authored in its name and its own text, with a label entry in
`data/authored/labels.json`:

- `data/authored/adv-001_SYNTHETIC_ADVERSARIAL_prompt_injection.txt`: a synthetic invoice carrying a deliberate prompt-injection
  attempt, added because none of DocsDue's text documents contains one.
- `data/authored/syn-002_SYNTHETIC_AUTHORED_two_page_invoice.txt`: an ordinary synthetic two-page invoice whose total is only on page
  2, added because none of DocsDue's text documents has a second page, so a wrong-page citation could not otherwise be tested.

Their hashes are in `data/authored/AUTHORED.tsv` and checked locally by `scripts/check_upstream.sh` and the tests.

## Provenance

The bytes were copied from DocsDue's release-candidate commit `800dd60` (a private commit, not in the public history). Every one of the
twelve files has the same git blob hash in that commit and in the pinned public commit `3ccb0c7`, and the same SHA-256 as in the
release candidate's file manifest. The public commit differs from the release candidate only in `Makefile` (one line) and the added
`LICENSE`, neither of which is vendored.
