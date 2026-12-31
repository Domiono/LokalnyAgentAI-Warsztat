#!/usr/bin/env bash
set -euo pipefail
test "${BOB_TEST_ONLY:-}" = 1
[[ "$(adb get-serialno)" == emulator-* ]]
app=$(realpath "${1:?pass exact disposable QA APK}")
remote=/data/local/tmp/bob-context-projection068.apk
trap 'adb shell rm -f "$remote" >/dev/null 2>&1 || true' EXIT
adb push "$app" "$remote";adb shell chmod 444 "$remote"
adb shell "CLASSPATH=$remote app_process /system/bin pl.localagent.ai.TestChatContextSnapshot068"
