#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
: "${ANDROID_HOME:?Use authorized runner SDK}"
BT="$ANDROID_HOME/build-tools/36.0.0"; AJ="$ANDROID_HOME/platforms/android-35/android.jar"
for f in "$BT/aapt2" "$BT/d8" "$BT/zipalign" "$BT/apksigner" "$AJ"; do test -e "$f"; done
# Packages are only official reviewed native AARs; no model weights, no library classes.
python verify_native_inputs.py
mkdir -p build/classes build/dex build/d8-vendor-diagnostic
# Separate, non-authoritative compatibility diagnostic: exact vendor Java25 jar,
# deliberately without its unresolved Kotlin/Gradle dependency closure.
python - <<'PY2'
from pathlib import Path
import zipfile,hashlib
with zipfile.ZipFile('../packages/litertlm-android-0.21.0.aar') as z:
 b=z.read('classes.jar')
 assert len(b)==275310
 Path('build/vendor-java25.jar').write_bytes(b)
 print("vendor classes.jar",len(b),hashlib.sha256(b).hexdigest())
PY2
set +e
timeout 90 "$BT/d8" --min-api 28 --lib "$AJ" --output build/d8-vendor-diagnostic build/vendor-java25.jar >build/d8-vendor-diagnostic.txt 2>&1
d8rc=$?
set -e
printf 'vendor D8 diagnostic exit=%s; does not establish transitive Kotlin runtime readiness\n' "$d8rc" | tee -a build/d8-vendor-diagnostic.txt
javac -encoding UTF-8 -source 8 -target 8 -classpath "$AJ" -d build/classes $(find src -name '*.java' -print)
"$BT/d8" --min-api 28 --lib "$AJ" --output build/dex $(find build/classes -name '*.class' -print)
"$BT/aapt2" link -I "$AJ" --manifest AndroidManifest.xml -o build/unsigned.apk
python - <<'PY'
from pathlib import Path
import zipfile
base=Path('build')
with zipfile.ZipFile(base/'unsigned.apk','a') as z:
 z.write(base/'dex/classes.dex','classes.dex',compress_type=zipfile.ZIP_DEFLATED)
 for p in (base/'lib').rglob('*.so'):z.write(p,p.relative_to(base).as_posix(),compress_type=zipfile.ZIP_STORED)
 for p in (base/'licenses').rglob('*'):
  if p.is_file(): z.write(p,'assets/'+p.relative_to(base).as_posix(),compress_type=zipfile.ZIP_DEFLATED)
PY
"$BT/zipalign" -P 16 -f 4 build/unsigned.apk build/aligned.apk
"$BT/zipalign" -c -P 16 4 build/aligned.apk
# Disposable test-only signing key, never user's release key; no artifacts uploaded.
keytool -genkeypair -keystore build/disposable.jks -storepass testprobe -keypass testprobe -alias probe -keyalg RSA -keysize 2048 -validity 1 -dname CN=DisposableProbe >/dev/null 2>&1
"$BT/apksigner" sign --ks build/disposable.jks --ks-pass pass:testprobe --key-pass pass:testprobe --out build/probe.apk build/aligned.apk
"$BT/apksigner" verify --verbose build/probe.apk
"$BT/aapt" dump permissions build/probe.apk > build/permissions.log
! grep -q 'android.permission.INTERNET' build/permissions.log
sha256sum build/probe.apk > build/apk-sha.txt
