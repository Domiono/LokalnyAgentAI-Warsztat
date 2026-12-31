#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
: "${ANDROID_HOME:?Ustaw ANDROID_HOME na folder SDK.}"
BT="$ANDROID_HOME/build-tools/36.0.0"; AJ="$ANDROID_HOME/platforms/android-35/android.jar"
OUT=$(mktemp -d); trap 'rm -rf "$OUT"' EXIT
mkdir -p "$OUT/classes" "$OUT/dex" "$OUT/package/lib/arm64-v8a"
# Use a clean temporary work directory on each invocation.
# Reuse the exact pinned MIT dependency locally, avoiding repeated network downloads.
J="$PWD/vendor/jsoup-1.24.1.jar"
test -f "$J" || { echo 'Missing pinned jsoup dependency.' >&2; exit 1; }
echo 'fabbb4aaf7fb5340aed0613826ecd110427999d765d8e0367cedde2950d7097c  '"$J" | sha256sum -c
javac -encoding UTF-8 -source 8 -target 8 -classpath "$AJ:$J" -d "$OUT/classes" $(find src -name '*.java' -print)
"$BT/d8" --min-api 28 --lib "$AJ" --output "$OUT/dex" $(find "$OUT/classes" -name '*.class' -print) "$J"
"$BT/aapt2" compile --dir res -o "$OUT/resources.zip"
"$BT/aapt2" link -I "$AJ" --manifest AndroidManifest.xml -o "$OUT/unsigned.apk" -A assets "$OUT/resources.zip"
cp "$OUT/dex/classes.dex" "$OUT/package/"
if [ "$#" -gt 0 ]; then
  native="$(realpath "$1")";test -f "$native/libagent_server.so"
  cp "$native"/*.so "$OUT/package/lib/arm64-v8a/"
else
  echo 'UWAGA: kompilacja kontrolna bez natywnego silnika; nie jest to pełne wydanie.' >&2
fi
OUT="$OUT" python3 - <<'PY'
import os,zipfile
from pathlib import Path
root=Path(os.environ['OUT']);base=root/'package'
with zipfile.ZipFile(root/'unsigned.apk','a',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(base.rglob('*')):
  if p.is_file():z.write(p,p.relative_to(base).as_posix())
PY
"$BT/zipalign" -P 16 -f 4 "$OUT/unsigned.apk" Bob-AI-unsigned.apk
"$BT/zipalign" -c -P 16 4 Bob-AI-unsigned.apk
"$BT/aapt" dump badging Bob-AI-unsigned.apk | head -15
