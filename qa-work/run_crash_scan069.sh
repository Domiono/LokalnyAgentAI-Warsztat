#!/usr/bin/env bash
set -euo pipefail
test "${BOB_TEST_ONLY:-}" = 1
[[ "$(adb get-serialno)" == emulator-* ]]
app=$(realpath "${1:?exact disposable QA APK}")
remote=/data/local/tmp/bob-crashscan069-test.apk
data=/data/local/tmp/bob-crashscan069-fixture
tmp=$(mktemp -d)
trap 'adb shell -n rm -rf "$remote" "$data" >/dev/null 2>&1 || true; rm -rf "$tmp"' EXIT
PYTHONPATH=bob-python python3 bob-python/crash_scan_fixture069.py "$tmp"
adb shell -n am force-stop pl.localagent.ai.bob
adb shell -n rm -rf "$data"
adb shell -n mkdir -p "$data"
adb push "$app" "$remote" </dev/null
adb shell -n chmod 444 "$remote"
for f in "$tmp"/*.log; do
 dest="$data/$(basename "$f")"
 adb push "$f" "$dest" </dev/null
 test "$(sha256sum "$f" | cut -d ' ' -f1)" = "$(adb shell -n sha256sum "$dest" | tr -d '\r' | cut -d ' ' -f1)"
done
test "$(adb shell -n "find '$data' -type f | wc -l" | tr -d '\r' | xargs)" = 11
echo 'Verified all 11 actual remote crash fixture SHA-256 values; launching full ART measurement.'
adb shell -n 'head -5 /proc/meminfo'
timeout --kill-after=10s 600s adb shell -n "CLASSPATH=$remote app_process /system/bin pl.localagent.ai.TestCrashScan069 $data"
