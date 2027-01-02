#!/usr/bin/env bash
set -euo pipefail
test "${BOB_ASPECT074_REVIEWED_NATIVE_GATE:-}" = 1
test "$(adb get-serialno)" = emulator-5554
test "$#" = 3
apk=$1;source=$2;proof=$3
remote=/data/local/tmp/bob-aspect074-owned
test -f "$apk";test -f "$source";test -d "$proof"
set +e
adb shell test -e "$remote";rc=$?
set -e
test "$rc" = 1
adb shell mkdir "$remote"
cleanup(){ prior=$?;trap - EXIT;test "$(adb get-serialno)" = emulator-5554;adb shell rm -rf "$remote";set +e;adb shell test -e "$remote";rc=$?;set -e;test "$rc" = 1;exit "$prior"; };trap cleanup EXIT
adb push "$apk" "$remote/probe.apk";adb shell chmod 444 "$remote/probe.apk"
adb push "$source" "$remote/square.png"
adb shell "CLASSPATH=$remote/probe.apk app_process /system/bin pl.localagent.ai.BaselineSquare074 $remote/square.png $remote/output" | tee "$proof/art-square.log"
python3 - "$proof" <<'PY'
import json,sys
from pathlib import Path
p=Path(sys.argv[1]);rows=[x.removeprefix('PASS_ART_SQUARE074 ')for x in (p/'art-square.log').read_text().splitlines()if x.startswith('PASS_ART_SQUARE074 ')]
assert len(rows)==1
r=json.loads(rows[0]);assert r['source_sha256']=='8848a1bd75bf7fd5f1b4bb19f1e1c39c087fc764f4fdd13f673afb7445951fd7' and len(r['map_file_sha256'])==5
(p/'art-square-proof.json').write_text(json.dumps(r,sort_keys=True)+'\n')
PY
