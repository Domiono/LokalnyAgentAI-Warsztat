#!/usr/bin/env bash
set -euo pipefail
test "${BOB_TEST_ONLY:-}" = 1
[[ "$(adb get-serialno)" == emulator-* ]]
app=$(realpath "${1:?exact disposable QA APK}")
remote=/data/local/tmp/bob-pbrauditrows069-test.apk
data=/data/local/tmp/bob-pbrauditrows069-fixture
tmp=$(mktemp -d)
trap 'adb shell rm -rf "$remote" "$data" >/dev/null 2>&1 || true; rm -rf "$tmp"' EXIT
PYTHONPATH=bob-python python3 bob-python/pbr_audit_rows_fixture069.py "$tmp"
adb shell mkdir -p "$data"
adb push "$app" "$remote";adb shell chmod 444 "$remote"
for folder in material small broken filters invalid; do
 adb shell mkdir -p "$data/$folder"
 for f in "$tmp/$folder"/*.png; do adb push "$f" "$data/$folder/$(basename "$f")"; done
done
adb shell "CLASSPATH=$remote app_process /system/bin pl.localagent.ai.TestPbrAuditRows069 $data"
