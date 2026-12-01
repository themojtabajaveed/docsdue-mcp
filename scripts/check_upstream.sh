#!/usr/bin/env bash
# Check that the vendored DocsDue code and the bundled data are exactly what VENDORED.md and data/README.md say.
#
#   scripts/check_upstream.sh            local hashes, then compare with the pinned public commit (needs network to github.com)
#   scripts/check_upstream.sh --offline  local hashes only
#
# Steps:
#   1. Local: recompute SHA-256 and the git blob hash of every file in vendor/VENDORED.tsv, data/DATA.tsv and
#      data/authored/AUTHORED.tsv; both must match. Authored files have no upstream copy, so they are checked here only.
#   2. Pinned: shallow-fetch the pinned commit and compare each recorded blob hash with the file at that commit; all must match.
#   3. Drift (information only): compare with upstream main and list vendored files that have changed there since the pin.
# Exit status: 0 when steps 1 and 2 pass, 1 on any mismatch, 2 on a usage or fetch error. Works with macOS's bash 3.2.
set -u
REPO_URL="https://github.com/themojtabajaveed/docsdue-missing-docs-agent"
PIN="3ccb0c7f48c74b537269cae3c94c8566a635fb9c"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OFFLINE=0
case "${1:-}" in --offline) OFFLINE=1 ;; "") ;; *) echo "usage: $0 [--offline]" >&2; exit 2 ;; esac

sha256() { if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | cut -d' ' -f1; else shasum -a 256 "$1" | cut -d' ' -f1; fi; }
fail=0

# rows: local_path <tab> upstream_path <tab> blob <tab> sha256
rows() {
  tail -n +2 "$ROOT/vendor/VENDORED.tsv" | awk -F'\t' '{print $1"\t"$2"\t"$3"\t"$4}'
  tail -n +2 "$ROOT/data/DATA.tsv" | awk -F'\t' '{print $1"\t"$1"\t"$2"\t"$3}'
}
authored_rows() { tail -n +2 "$ROOT/data/authored/AUTHORED.tsv" | awk -F'\t' '{print $1"\t"$1"\t"$2"\t"$3}'; }

echo "1. local hashes"
n=0; bad=0
while IFS="$(printf '\t')" read -r lp up blob sha; do
  n=$((n+1)); f="$ROOT/$lp"
  if [ ! -f "$f" ]; then echo "   MISSING  $lp"; bad=$((bad+1)); continue; fi
  got_sha="$(sha256 "$f")"; got_blob="$(git hash-object "$f")"
  if [ "$got_sha" != "$sha" ] || [ "$got_blob" != "$blob" ]; then echo "   CHANGED  $lp"; bad=$((bad+1)); fi
done <<ROWS
$(rows)
$(authored_rows)
ROWS
echo "   $n files ($(authored_rows | wc -l | tr -d ' ') authored), $bad mismatched"; [ "$bad" -eq 0 ] || fail=1

if [ "$OFFLINE" -eq 1 ]; then echo "2. pinned commit: skipped (--offline)"; exit $fail; fi

TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
git -C "$TMP" init -q
if ! git -C "$TMP" fetch -q --depth 1 "$REPO_URL" "$PIN" 2>/dev/null; then echo "2. pinned commit: could not fetch $PIN from $REPO_URL" >&2; exit 2; fi

echo "2. pinned commit $PIN"
n=0; bad=0
while IFS="$(printf '\t')" read -r lp up blob sha; do
  n=$((n+1)); got="$(git -C "$TMP" rev-parse "FETCH_HEAD:$up" 2>/dev/null || echo absent)"
  if [ "$got" != "$blob" ]; then echo "   DIFFERS  $up (pinned: $got, recorded: $blob)"; bad=$((bad+1)); fi
done <<ROWS
$(rows)
ROWS
echo "   $n files, $bad differ from the pinned commit"; [ "$bad" -eq 0 ] || fail=1

echo "3. drift since the pin (information only)"
if git -C "$TMP" fetch -q --depth 1 "$REPO_URL" HEAD 2>/dev/null; then
  head="$(git -C "$TMP" rev-parse FETCH_HEAD)"; changed=0
  while IFS="$(printf '\t')" read -r lp up blob sha; do
    got="$(git -C "$TMP" rev-parse "$head:$up" 2>/dev/null || echo absent)"
    if [ "$got" != "$blob" ]; then echo "   changed upstream: $up"; changed=$((changed+1)); fi
  done <<ROWS
$(tail -n +2 "$ROOT/vendor/VENDORED.tsv" | awk -F'\t' '{print $1"\t"$2"\t"$3"\t"$4}')
ROWS
  if [ "$head" = "$PIN" ]; then echo "   upstream HEAD is the pinned commit"; else echo "   upstream HEAD $head: $changed vendored file(s) changed since the pin"; fi
else
  echo "   could not fetch upstream HEAD; drift not checked"
fi
exit $fail
