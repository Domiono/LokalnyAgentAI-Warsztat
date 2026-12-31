#!/usr/bin/env bash
set -euo pipefail
test "${BOB_TEST_ONLY:-}" = 1
[[ "$(adb get-serialno)" == emulator-* ]]
app=$(realpath "${1:?exact disposable QA APK}")
remote=/data/local/tmp/bob-glbalias069-test.apk
data=/data/local/tmp/bob-glbalias069-fixture
tmp=$(mktemp -d)
trap 'adb shell rm -rf "$remote" "$data" >/dev/null 2>&1 || true; rm -rf "$tmp"' EXIT
PYTHONPATH=bob-python python3 - "$tmp" <<'PY'
import sys
from pathlib import Path
from glb_alias_validation_fixture069 import make
for name,raw in make().items():(Path(sys.argv[1])/name).write_bytes(raw)
PY
adb shell mkdir -p "$data"
adb push "$app" "$remote";adb shell chmod 444 "$remote"
for f in "$tmp"/*.glb; do adb push "$f" "$data/$(basename "$f")"; done
adb shell "CLASSPATH=$remote app_process /system/bin pl.localagent.ai.TestGlbAliasValidation069 $data"
