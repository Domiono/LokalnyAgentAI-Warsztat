#!/usr/bin/env bash
set -euo pipefail
test "${BOB_TEST_ONLY:-}" = 1
[[ "$(adb get-serialno)" == emulator-* ]]
app=$(realpath "${1:?exact disposable QA APK}")
remote=/data/local/tmp/bob-godotrefs069-test.apk
data=/data/local/tmp/bob-godotrefs069-fixture
tmp=$(mktemp -d)
trap 'adb shell -n rm -rf "$remote" "$data" >/dev/null 2>&1 || true; rm -rf "$tmp"' EXIT
PYTHONPATH=bob-python python3 bob-python/godot_refs_fixture069.py "$tmp"
# Load all paths before ADB: a shell subprocess inherited the previous
# process-substitution stdin and could drain the remaining path records.
mapfile -d '' -t fixtures < <(find "$tmp" -type f -print0 | sort -z)
test "${#fixtures[@]}" = 33
adb shell -n am force-stop pl.localagent.ai.bob
adb shell -n rm -rf "$data"
adb shell -n mkdir -p "$data"
adb push "$app" "$remote" </dev/null
adb shell -n chmod 444 "$remote"
for f in "${fixtures[@]}"; do
 rel="${f#"$tmp/"}"
 adb shell -n mkdir -p "$data/$(dirname "$rel")"
 adb push "$f" "$data/$rel" </dev/null
 local_sha=$(sha256sum "$f" | cut -d ' ' -f1)
 actual_sha=$(adb shell -n sha256sum "$data/$rel" | tr -d '\r' | cut -d ' ' -f1)
 test "$local_sha" = "$actual_sha"
done
test "$(adb shell -n "find '$data' -type f | wc -l" | tr -d '\r' | xargs)" = 33
echo 'Verified all 33 actual remote fixture file SHA-256 values; launching ART full 30-scene measurement.'
adb shell -n 'head -5 /proc/meminfo'
adb shell -n "CLASSPATH=$remote app_process /system/bin pl.localagent.ai.TestGodotRefs069 $data"
