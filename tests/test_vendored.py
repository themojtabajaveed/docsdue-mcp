"""Vendored-hash check: recompute every vendored and bundled file's SHA-256 and git blob hash, and compare them with VENDORED.md.

VENDORED.md is what a reader sees, so it is the reference here: every row of its two tables (vendored code, and the vendored manifest)
must match the file on disk, link to the pinned public commit, and agree with the machine-readable vendor/VENDORED.tsv. The hashes are
computed in Python (a git blob hash is SHA-1 over "blob <size>\\0" plus the bytes), so this needs no git binary. scripts/check_upstream.sh
additionally compares against the pinned commit on GitHub where the network allows."""
import csv
import hashlib
import re

from docsdue_mcp._paths import ROOT

PIN = "3ccb0c7f48c74b537269cae3c94c8566a635fb9c"
REPO = "https://github.com/themojtabajaveed/docsdue-missing-docs-agent"
ROW = re.compile(r"^\| `(?P<local>[^`]+)` \| \[`(?P<up>[^`]+)`\]\((?P<url>[^)]+)\) "
                 r"\| `(?P<blob>[0-9a-f]{40})` \| `(?P<sha>[0-9a-f]{64})` \| (?P<size>\d+) \|$")


def git_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def rows_in_vendored_md():
    return [m.groupdict() for line in (ROOT / "VENDORED.md").read_text(encoding="utf-8").splitlines() if (m := ROW.match(line))]


def test_every_row_of_vendored_md_matches_the_file_on_disk():
    rows = rows_in_vendored_md()
    assert len(rows) == 13                                   # 12 vendored code files + the vendored manifest
    for r in rows:
        data = (ROOT / r["local"]).read_bytes()
        assert hashlib.sha256(data).hexdigest() == r["sha"], r["local"]
        assert git_blob(data) == r["blob"], r["local"]
        assert len(data) == int(r["size"]), r["local"]
        assert r["url"] == f"{REPO}/blob/{PIN}/{r['up']}", r["local"]


def test_vendored_md_and_the_tsv_lists_agree():
    md = {r["local"]: (r["blob"], r["sha"]) for r in rows_in_vendored_md()}
    with open(ROOT / "vendor" / "VENDORED.tsv", encoding="utf-8", newline="") as f:
        code = {r["vendored_path"]: (r["git_blob"], r["sha256"]) for r in csv.DictReader(f, delimiter="\t")}
    with open(ROOT / "data" / "DATA.tsv", encoding="utf-8", newline="") as f:
        data = {r["path"]: (r["git_blob"], r["sha256"]) for r in csv.DictReader(f, delimiter="\t")}
    assert {k: md[k] for k in code} == code                       # every vendored code file is in VENDORED.md with the same hashes
    assert md["data/eval/manifests/dev_v1.json"] == data["data/eval/manifests/dev_v1.json"]
    assert set(md) == set(code) | {"data/eval/manifests/dev_v1.json"}


def test_every_bundled_data_file_matches_its_recorded_hashes():
    for tsv in (ROOT / "data" / "DATA.tsv", ROOT / "data" / "authored" / "AUTHORED.tsv"):
        with open(tsv, encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                b = (ROOT / r["path"]).read_bytes()
                assert (hashlib.sha256(b).hexdigest(), git_blob(b), len(b)) == (r["sha256"], r["git_blob"], int(r["size_bytes"])), r["path"]
