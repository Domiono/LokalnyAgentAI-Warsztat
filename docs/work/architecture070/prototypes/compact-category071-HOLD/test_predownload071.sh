#!/usr/bin/env bash
# Runs the exact wrapper only up to the first asset request. Never executes asset070.py.
set -euo pipefail
proposal=$(realpath "$(dirname "$0")")
real_python=$(command -v python)
root=$(mktemp -d "${TMPDIR:-/tmp}/bob-category-predownload-XXXXXXXX")
cleanup() { rm -rf -- "$root"; }
trap cleanup EXIT
mkdir "$root/shim"
cat > "$root/shim/python" <<'SHIM'
#!/usr/bin/env bash
set -euo pipefail
if [[ "${1:-}" == */asset070.py ]]; then
  test "${*: -1}" = runtime
  test "$PWD" = "$FIXTURE_CWD"
  test -d "$FIXTURE_SCRATCH/blind"
  test -z "$(find "$FIXTURE_SCRATCH" -name '*.gguf' -print -quit)"
  test ! -e "$FIXTURE_SCRATCH/runtime"
  "$REAL_PYTHON" - "$FIXTURE_SCRATCH/blind" <<'PY'
import pathlib,json,hashlib,sys
p=pathlib.Path(sys.argv[1]);pins=json.loads((p/'pins.json').read_text());assert {x.name for x in p.iterdir()}==set(pins['blind'])|{'pins.json'}
assert all(hashlib.sha256((p/n).read_bytes()).hexdigest()==h for n,h in pins['blind'].items())
rows=json.loads((p/'requests.json').read_text());assert len(rows)==28 and all(set(x)=={'id','context','text'} for x in rows)
assert [x['id'] for x in rows]==[f'{i:02}' for i in range(1,29)]
assert not (p/'gold.json').exists() and not (p/'baseline.json').exists() and not (p/'score_category.py').exists()
print('PASS exact staged blind28, no gold/baseline/scorer/model/runtime')
PY
  echo 'STOP BEFORE FIRST ASSET REQUEST (fixture, not inference)'
  exit 79
fi
if [[ "${FIXTURE_HOST_ONLY:-0}" = 1 && "${1:-}" = category_driver.py && "${2:-}" = --host-preflight ]]; then
  test "$PWD" = "$FIXTURE_SCRATCH/blind"
  echo 'SYNTHETIC host-preflight sentinel only; actual host guard separately attempted'
  exit 0
fi
exec "$REAL_PYTHON" "$@"
SHIM
cat > "$root/shim/curl" <<'SHIM'
#!/usr/bin/env bash
echo 'FAIL unexpected network call' >&2
exit 98
SHIM
chmod +x "$root/shim/"*
export REAL_PYTHON="$real_python" FIXTURE_CWD="$PWD" RUNNER_TEMP="$root" BOB_CATEGORY071_RESEARCH_ONLY=ROOT_REVIEWED_BIELIK_CATEGORY_SYNTHETIC_28
export PATH="$root/shim:$PATH"
run() {
  export FIXTURE_SCRATCH
  FIXTURE_SCRATCH=$(mktemp -d "$root/bob-compact-category071-XXXXXXXX")
  set +e
  bash "$proposal/one-shot-host.sh.inert" "$proposal" "$FIXTURE_SCRATCH" > "$root/out" 2>&1
  rc=$?
  set -e
  cat "$root/out"
  test ! -e "$FIXTURE_SCRATCH"
  if grep -Fq 'STOP BEFORE FIRST ASSET REQUEST' "$root/out"; then
    test "$rc" = 79;echo 'PASS exact wrapper reached intercepted pre-download boundary and removed scratch';return 0
  fi
  echo "Actual local preflight stopped before asset boundary, rc=$rc; no download"
  if grep -Fq "RuntimeError: cgroup unavailable" "$root/out"; then return 75; fi
  return 2
}
if run; then echo 'Actual local host resource preflight passed'; else
  rc=$?;test "$rc" = 75
  # Only a synthetic path check for unavailable local cgroup; never mask another failure.
  export FIXTURE_HOST_ONLY=1
  run
fi
