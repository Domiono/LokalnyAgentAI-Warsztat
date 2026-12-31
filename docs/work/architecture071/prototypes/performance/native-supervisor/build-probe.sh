#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
: "${ANDROID_HOME:?Use authorized runner SDK}"
BT="$ANDROID_HOME/build-tools/36.0.0"; AJ="$ANDROID_HOME/platforms/android-35/android.jar"
NDK="$ANDROID_HOME/ndk/28.2.13676358/toolchains/llvm/prebuilt/linux-x86_64/bin"
for f in "$BT/aapt2" "$BT/d8" "$BT/zipalign" "$BT/apksigner" "$AJ" "$NDK/llvm-readelf"; do test -e "$f"; done
mkdir -p build/classes build/dex
for key in arm64 x86_64;do
 case "$key" in arm64) cc=aarch64-linux-android28-clang;abi=arm64-v8a;;x86_64)cc=x86_64-linux-android28-clang;abi=x86_64;;esac
 out="build/lib/$abi";mkdir -p "$out"
 "$NDK/$cc" -std=c11 -O2 -Wall -Wextra -Werror -fPIE -pie -Wl,-z,relro,-z,now -Wl,-z,max-page-size=16384 -Wl,-z,common-page-size=16384 supervisor.c -o "$out/libbob_owned_supervisor.so"
 "$NDK/$cc" -std=c11 -O2 -Wall -Wextra -Werror -fPIE -pie -Wl,-z,relro,-z,now -Wl,-z,max-page-size=16384 -Wl,-z,common-page-size=16384 worker.c -o "$out/libbob_qa_worker.so"
 for f in "$out/"*.so;do "$NDK/llvm-readelf" -h -lW -d "$f" > "build/$abi-$(basename "$f").elf.txt";done
 sha256sum "$out/"*.so > "build/$abi-sha256.txt"
done
python3 verify_elf.py >build/elf-proof.json
javac -encoding UTF-8 -source 8 -target 8 -classpath "$AJ" -d build/classes $(find src -name '*.java' -print)
"$BT/d8" --min-api 28 --lib "$AJ" --output build/dex $(find build/classes -name '*.class' -print)
"$BT/aapt2" link -I "$AJ" --manifest AndroidManifest.xml -o build/unsigned.apk
python3 - <<'PY'
from pathlib import Path
import zipfile
base=Path('build')
with zipfile.ZipFile(base/'unsigned.apk','a') as z:
 z.write(base/'dex/classes.dex','classes.dex',compress_type=zipfile.ZIP_DEFLATED)
 for p in (base/'lib').rglob('*.so'):z.write(p,p.relative_to(base).as_posix(),compress_type=zipfile.ZIP_STORED)
PY
"$BT/zipalign" -P 16 -f 4 build/unsigned.apk build/aligned.apk
"$BT/zipalign" -c -P 16 4 build/aligned.apk
keydir=$(mktemp -d)
trap 'rm -rf "$keydir"' EXIT
pw=$(openssl rand -hex 18)
keytool -genkeypair -keystore "$keydir/qa.jks" -storepass "$pw" -keypass "$pw" -alias probe -keyalg RSA -keysize 2048 -validity 1 -dname CN=DisposableSupervisorProbe >/dev/null 2>&1
"$BT/apksigner" sign --ks "$keydir/qa.jks" --ks-pass "pass:$pw" --key-pass "pass:$pw" --out build/probe.apk build/aligned.apk
"$BT/apksigner" verify --verbose build/probe.apk
"$BT/aapt" dump permissions build/probe.apk > build/permissions.log
! grep -q 'uses-permission:' build/permissions.log
python3 verify_elf.py --apk >build/elf-apk-proof.json
sha256sum build/probe.apk > build/apk-sha.txt
