#!/usr/bin/env bash
set -euo pipefail
test "${BOB_TEST_ONLY:-}" = 1
[[ "$(adb get-serialno)" == emulator-* ]]
app=$(realpath "${1:?exact disposable QA APK}")
remote=/data/local/tmp/bob-godotrefs069-test.apk
data=/data/local/tmp/bob-godotrefs069-fixture
tmp=$(mktemp -d)
trap 'adb shell rm -rf "$remote" "$data" >/dev/null 2>&1 || true; rm -rf "$tmp"' EXIT
PYTHONPATH=bob-python python3 bob-python/godot_refs_fixture069.py "$tmp"
adb shell mkdir -p "$data"
adb push "$app" "$remote";adb shell chmod 444 "$remote"
while IFS= read -r -d '' f; do
 rel="${f#"$tmp/"}"; adb shell mkdir -p "$data/$(dirname "$rel")"; adb push "$f" "$data/$rel"
done < <(find "$tmp" -type f -print0)
adb shell "CLASSPATH=$remote app_process /system/bin pl.localagent.ai.TestGodotRefs069 $data"
