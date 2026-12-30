#!/usr/bin/env bash
# Work on a throwaway SDK copy. The installed workspace is never modified.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
: "${MARROW_SDK:?Set MARROW_SDK to the SDK directory of Marrow 0.3.25}"
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
mkdir "$tmp/src"
cp -R "$MARROW_SDK/." "$tmp/src/"
cd "$tmp/src"
mkdir mod
cp "$root"/mod/*.blood "$root/tests/area_bench.blood" mod/
python3 - <<'PY'
from pathlib import Path
for path, before, after in [
    ("workspace.blood", "members: [", 'members: ["mod",'),
    ("mod/package.blood", '"marrow.blood"', '"mod/marrow.blood"'),
]:
    source = Path(path).read_text()
    if source.count(before) != 1:
        raise SystemExit(f"Unexpected SDK workspace format in {path}")
    Path(path).write_text(source.replace(before, after))
PY
for action in check lint test; do
    blood --db "$tmp/db" "$action" mininggadgets
done
blood --db "$tmp/db" bench --samples 11 --warmup-ms 100 --min-ms 200 mod/area_bench.blood
