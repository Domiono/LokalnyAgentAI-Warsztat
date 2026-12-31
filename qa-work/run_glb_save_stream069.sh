#!/usr/bin/env bash
set -euo pipefail
test "${BOB_TEST_ONLY:-}" = 1
[[ "$(adb get-serialno)" == emulator-* ]]
app=$(realpath "${1:?exact disposable QA APK}")
remote=/data/local/tmp/bob-glbsavestream069-test.apk
data=/data/local/tmp/bob-glbsavestream069-fixture
tmp=$(mktemp -d)
trap 'adb shell rm -rf "$remote" "$data" >/dev/null 2>&1 || true; rm -rf "$tmp"' EXIT
PYTHONPATH=bob-python python3 bob-python/glb_save_stream_native_fixture069.py "$tmp"
adb shell mkdir -p "$data"
adb push "$app" "$remote";adb shell chmod 444 "$remote"
for f in "$tmp"/*.zip "$tmp"/*.glb "$tmp"/*.txt; do adb push "$f" "$data/$(basename "$f")"; done
adb push "$tmp/wrong" "$data/"
adb shell "CLASSPATH=$remote app_process /system/bin pl.localagent.ai.TestGlbSaveStream069 $data"
