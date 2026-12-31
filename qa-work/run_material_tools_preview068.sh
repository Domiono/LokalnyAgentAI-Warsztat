#!/usr/bin/env bash
set -euo pipefail
test "${BOB_TEST_ONLY:-}" = 1
[[ "$(adb get-serialno)" == emulator-* ]]
app=$(realpath "${1:?pass exact disposable QA APK}")
remote=/data/local/tmp/bob-materialpreview068-test.apk
data=/data/local/tmp/bob-materialpreview068-fixture
trap 'adb shell rm -rf "$remote" "$data" >/dev/null 2>&1 || true' EXIT
adb shell rm -rf "$data"
adb push "$app" "$remote";adb shell chmod 444 "$remote"
adb shell "CLASSPATH=$remote app_process /system/bin pl.localagent.ai.TestMaterialToolsPreview068 $data"
