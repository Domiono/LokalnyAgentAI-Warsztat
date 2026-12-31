#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
: "${ANDROID_HOME:?Use authorized runner SDK}"
BT="$ANDROID_HOME/build-tools/36.0.0"; AJ="$ANDROID_HOME/platforms/android-35/android.jar"
for f in "$BT/aapt2" "$BT/d8" "$BT/zipalign" "$BT/apksigner" "$AJ"; do test -e "$f"; done
NDK="$ANDROID_HOME/ndk/28.2.13676358/toolchains/llvm/prebuilt/linux-x86_64/bin"
mkdir -p build/classes build/dex
python verify_release.py > build/vendor-proof.json
for key in arm64 x86_64;do
 case "$key" in arm64) cc=aarch64-linux-android28-clang;abi=arm64-v8a;;x86_64)cc=x86_64-linux-android28-clang;abi=x86_64;;esac
 out="build/lib/$abi";mkdir -p "$out"
 cp "build/vendor/lib/android_$key/liblitert-lm.so" "$out/"
 "$NDK/$cc" -std=c11 -Wall -Wextra -Werror -O2 -fPIC -shared -I build/vendor/include c_api_guard.c jni_bridge.c -L "$out" -Wl,--no-undefined -Wl,-soname,libbob_capi_probe.so -Wl,-z,relro,-z,now -Wl,-rpath,'$ORIGIN' -l:liblitert-lm.so -o "$out/libbob_capi_probe.so"
 "$NDK/llvm-readelf" -h -d -Ws "$out/libbob_capi_probe.so" > "build/$abi-link-proof.txt"
 grep -q Java_pl_bob_capiprobe_NativeCapi_nativeNoModelGuard "build/$abi-link-proof.txt"
 sha256sum "$out/"*.so > "build/$abi-sha256.txt"
done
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
 for p in (base/'vendor/licenses').rglob('*'):
  if p.is_file():z.write(p,'assets/vendor-licenses/'+p.relative_to(base/'vendor/licenses').as_posix(),compress_type=zipfile.ZIP_DEFLATED)
 z.write(base/'vendor/LICENSE','assets/vendor-licenses/LICENSE',compress_type=zipfile.ZIP_DEFLATED)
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
rm -f build/disposable.jks
