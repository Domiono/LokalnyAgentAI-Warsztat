#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
: "${ANDROID_HOME:?authorized runner SDK}"
BT="$ANDROID_HOME/build-tools/36.0.0"; AJ="$ANDROID_HOME/platforms/android-35/android.jar";NDK="$ANDROID_HOME/ndk/28.2.13676358"
CC="$NDK/toolchains/llvm/prebuilt/linux-x86_64/bin"
PIN=7b923e60af99239b876f33c192b736623ab573cf
mkdir -p build/classes build/dex build/lib/x86_64 build/cross
git init -q engine
git -C engine fetch -q --depth=1 https://github.com/ggml-org/llama.cpp.git "$PIN"
git -C engine checkout --detach FETCH_HEAD
test "$(git -C engine rev-parse HEAD)" = "$PIN"
echo "$PIN" >build/source-revision.txt
# Exact MIT license from shipped Bob source, not a new unlicensed library.
cmp engine/LICENSE LICENSE-llama.txt
sha256sum engine/LICENSE >build/license-sha.txt
cmake -S engine -B build-engine -G Ninja -DCMAKE_TOOLCHAIN_FILE="$NDK/build/cmake/android.toolchain.cmake" \
 -DANDROID_ABI=x86_64 -DANDROID_PLATFORM=android-28 -DANDROID_STL=c++_static \
 -DCMAKE_BUILD_TYPE=Release -DGGML_NATIVE=OFF -DGGML_OPENMP=OFF -DGGML_AVX=OFF \
 -DGGML_AVX2=OFF -DGGML_FMA=OFF -DGGML_F16C=OFF -DGGML_BMI2=OFF -DGGML_LLAMAFILE=OFF \
 -DBUILD_SHARED_LIBS=OFF -DLLAMA_OPENSSL=OFF -DLLAMA_CURL=OFF -DLLAMA_BUILD_TESTS=OFF \
 -DLLAMA_BUILD_EXAMPLES=OFF -DLLAMA_BUILD_SERVER=ON -DLLAMA_BUILD_TOOLS=ON -DLLAMA_BUILD_UI=OFF \
 -DCMAKE_EXE_LINKER_FLAGS='-Wl,-z,max-page-size=16384 -Wl,-z,common-page-size=16384'
cmake --build build-engine --target llama-server -j 3 >build/llama-build.log 2>&1 || { tail -100 build/llama-build.log;exit 1; }
# The pinned Release build emitted non-loadable debug sections >128 MiB.
# Preserve the original size ceiling and audit mapped byte equality after debug-only stripping.
"$CC/llvm-readelf" -h -lW -d build-engine/bin/llama-server >build/llama-before-strip.elf.txt
"$CC/llvm-strip" --strip-debug -o build/lib/x86_64/libagent_server.so build-engine/bin/llama-server
python3 verify_strip.py build-engine/bin/llama-server build/lib/x86_64/libagent_server.so >build/strip-proof.json
for abi in x86_64 aarch64;do
 out=build/cross/libbob_model_supervisor-arm64.so; [[ "$abi" != x86_64 ]] || out=build/lib/x86_64/libbob_model_supervisor.so
 "$CC/$abi-linux-android28-clang" -std=c11 -O2 -Wall -Wextra -Werror -fPIE -pie -Wl,-z,relro,-z,now -Wl,-z,max-page-size=16384 -Wl,-z,common-page-size=16384 model_supervisor.c -o "$out"
done
for f in build/lib/x86_64/*.so build/cross/*.so;do "$CC/llvm-readelf" -h -lW -d "$f" >"build/$(basename "$f").elf.txt";done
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
 z.write('LICENSE-llama.txt','assets/LICENSE-llama.txt')
 for p in (base/'lib').rglob('*.so'):z.write(p,p.relative_to(base).as_posix(),compress_type=zipfile.ZIP_STORED)
PY
"$BT/zipalign" -P 16 -f 4 build/unsigned.apk build/aligned.apk
"$BT/zipalign" -c -P 16 4 build/aligned.apk
keydir=$(mktemp -d)
trap 'rm -rf "$keydir"' EXIT
pw=$(openssl rand -hex 18)
keytool -genkeypair -keystore "$keydir/qa.jks" -storepass "$pw" -keypass "$pw" -alias probe -keyalg RSA -keysize 2048 -validity 1 -dname CN=DisposableLlamaProbe >/dev/null 2>&1
"$BT/apksigner" sign --ks "$keydir/qa.jks" --ks-pass "pass:$pw" --key-pass "pass:$pw" --out build/probe.apk build/aligned.apk
"$BT/apksigner" verify --verbose build/probe.apk
"$BT/aapt" dump permissions build/probe.apk >build/permissions.log
! grep -q 'uses-permission:' build/permissions.log
python3 verify_elf.py --apk >build/elf-apk-proof.json
sha256sum build/probe.apk >build/apk-sha.txt
