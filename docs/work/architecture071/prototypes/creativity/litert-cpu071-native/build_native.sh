#!/usr/bin/env bash
# Exact two ABI crosslinks; no Android runtime execution here.
set -euo pipefail
umask 077
here=$(cd -- "$(dirname -- "$0")" && pwd)
scratch=$(realpath -- "$1")
[[ -d "$scratch" && ! -L "$scratch" && ! -e "$scratch/ndk" && ! -e "$scratch/build" ]]
python3 "$here/provision_litert.py" "$scratch"
curl --fail --location --proto '=https' --proto-redir '=https' --max-time 300 --max-filesize 738633529 'https://dl.google.com/android/repository/android-ndk-r30-linux.zip' -o "$scratch/ndk-r30.zip"
python3 - "$here/ndk-pins.json" "$scratch/ndk-r30.zip" <<'PY'
import hashlib,json,pathlib,sys
p=pathlib.Path(sys.argv[2]);pin=json.load(open(sys.argv[1]));assert p.stat().st_size==pin['bytes']
a=hashlib.sha1();b=hashlib.sha256()
with p.open('rb') as f:
 for x in iter(lambda:f.read(1024*1024),b''):a.update(x);b.update(x)
assert a.hexdigest()==pin['official_sha1'] and b.hexdigest()==pin['sha256'];print('exact NDK archive',p.stat().st_size,b.hexdigest())
PY
mkdir "$scratch/ndk";timeout -k 5s 180s unzip -q "$scratch/ndk-r30.zip" -d "$scratch/ndk"
ndk="$scratch/ndk/android-ndk-r30";grep -Fx 'Pkg.Revision = 30.0.16248370' "$ndk/source.properties"
python3 - "$here/ndk-pins.json" "$ndk" <<'PY'
import hashlib,json,pathlib,sys
root=pathlib.Path(sys.argv[2]).resolve()
for n,h in json.load(open(sys.argv[1]))['toolchain_sha256'].items():
 p=(root/n).resolve();assert p.is_relative_to(root) and p.is_file()
 with p.open('rb') as f:actual=hashlib.file_digest(f,'sha256').hexdigest()
 assert actual==h,n;print('verified NDK member',n,actual)
PY
bin="$ndk/toolchains/llvm/prebuilt/linux-x86_64/bin";clang="$bin/clang++";readelf="$bin/llvm-readelf"
"$clang" --version
sdk="$scratch/litert-sdk/litert_cc_sdk";aar="$scratch/litert-aar";build="$scratch/build"
mkdir -p "$build/litert/build_common"
# Exact official template rendered for client API header CPU/NPU-disabled build.
python3 - "$sdk/litert/build_common/build_config.h.in" "$build/litert/build_common/build_config.h" <<'PY'
import pathlib,sys
s=pathlib.Path(sys.argv[1]).read_text()
for name in ['LITERT_BUILD_CONFIG_DISABLE_GPU','LITERT_BUILD_CONFIG_DISABLE_NPU']:
 old='#cmakedefine01 '+name;assert s.count(old)==1;s=s.replace(old,'#define '+name+' 1')
pathlib.Path(sys.argv[2]).write_text(s)
PY
python3 "$here/generate_fixture_header.py" "$build/fixture_bytes.h"
python3 "$here/build_arithmetic.py" "$build/model.tflite"
python3 "$here/verify_arithmetic.py" "$build/model.tflite"
for mode in arm64 emulator-x64;do
 if [[ "$mode" = arm64 ]];then abi=arm64-v8a;target=aarch64-linux-android28;guard=();else abi=x86_64;target=x86_64-linux-android35;guard=(-DBOB_WORKER_QA_X64=1);fi
 mkdir "$build/$mode"
 lib="$aar/jni/$abi/libLiteRt.so";worker="$build/$mode/bob-litert-qa"
 python3 "$here/verify_elf.py" "$lib" "$mode" runtime
 "$clang" --target="$target" -std=c++17 -Wall -Wextra -Werror -fPIE -pie -static-libstdc++ -Wl,-z,max-page-size=16384 -Wl,-z,relro -Wl,-z,now -Wl,--no-undefined -I "$sdk" -I "$build" -include "$here/android_target_guard.h" "${guard[@]}" -x c++ "$here/worker.cpp.proposal" -x none "$lib" -llog -ldl -lm -lEGL -lGLESv3 -o "$worker"
 python3 "$here/verify_elf.py" "$worker" "$mode" worker
 "${readelf}" -Ws "$worker" > "$build/$mode/worker-symbols.txt"
 "${readelf}" -Ws "$lib" > "$build/$mode/runtime-symbols.txt"
 python3 - "$here/actual-host-proof.json" "$build/$mode/worker-symbols.txt" "$build/$mode/runtime-symbols.txt" <<'PY'
import json,pathlib,sys
names=set(json.load(open(sys.argv[1]))['host_object']['undefined_c_api']);assert len(names)==30
w=pathlib.Path(sys.argv[2]).read_text().splitlines();r=pathlib.Path(sys.argv[3]).read_text().splitlines()
imports={l.split()[-1].split('@')[0] for l in w if ' UND ' in l and len(l.split())>7};exports={l.split()[-1].split('@')[0] for l in r if ' UND ' not in l and len(l.split())>7}
assert names<=imports and names<=exports,(names-imports,names-exports)
print('PASS all30 actual linked LiteRT C API imports matched exact runtime exports incl resize/layout/run')
PY
 done
# Preserve both independently verified work products until outer scoped cleanup.
echo 'PASS actual ARM64 API28 and x86_64 API35 worker link; ARM64 not executed'
