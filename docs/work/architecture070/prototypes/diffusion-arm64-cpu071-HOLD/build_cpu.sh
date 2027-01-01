#!/usr/bin/env bash
# Build-only, no execution of result or model. Caller owns fresh disposable scratch.
set -euo pipefail
umask 077
here=$(cd -- "$(dirname -- "$0")" && pwd)
scratch=$(realpath -- "$1")
ndkzip=$(realpath -- "$2")
[[ -d "$scratch" && ! -e "$scratch/build-cpu" && ! -e "$scratch/ndk" ]]
python3 "$here/check_sources.py" "$scratch"
test ! -e "$scratch/headers" && test ! -e "$scratch/loader"
# Vendor-published archive SHA1 and exact length before extraction or execution.
# SHA256 from first actual exact vendor-checksummed run, now independently required.
python3 - "$here/pins.json" "$ndkzip" <<'PY'
import hashlib,json,pathlib,sys
pin=json.load(open(sys.argv[1]))['ndk'];p=pathlib.Path(sys.argv[2])
assert p.stat().st_size==pin['bytes']
sha1=hashlib.sha1(); sha256=hashlib.sha256()
with p.open('rb') as f:
 for b in iter(lambda:f.read(1024*1024),b''):sha1.update(b);sha256.update(b)
assert sha1.hexdigest()==pin['official_sha1']
assert sha256.hexdigest()==pin['sha256']
print('NDK exact vendor size/SHA1, observed SHA256='+sha256.hexdigest())
PY
mkdir "$scratch/ndk"
timeout -k 5s 180s unzip -q "$ndkzip" -d "$scratch/ndk"
ndk="$scratch/ndk/android-ndk-r30"
grep -Fx 'Pkg.Revision = 30.0.16248370' "$ndk/source.properties"
tool="$ndk/build/cmake/android.toolchain.cmake"
readelf="$ndk/toolchains/llvm/prebuilt/linux-x86_64/bin/llvm-readelf"
clang="$ndk/toolchains/llvm/prebuilt/linux-x86_64/bin/clang++"
[[ -f "$tool" && -x "$readelf" && -x "$clang" ]]
# Bind the extracted exact toolchain/legacy implementation and compiler/ELF tool to reviewed bytes before use.
python3 - "$here/pins.json" "$ndk" <<'PYTHON'
import hashlib,json,pathlib,sys
pin=json.load(open(sys.argv[1]))['ndk']['toolchain_sha256'];root=pathlib.Path(sys.argv[2]).resolve()
for name,expected in pin.items():
 p=(root/name).resolve();assert p.is_relative_to(root) and p.is_file()
 with p.open('rb') as f:actual=hashlib.file_digest(f,'sha256').hexdigest()
 assert actual==expected,name
 print('verified toolchain member',name,actual)
PYTHON
"$clang" --version
sha256sum "$(realpath "$clang")" "$tool" "$readelf"
# Explicitly disable GPU/opencl/RPC, frontend/examples, dynamic backends, optional package fetches.
# CMake and Ninja from the standard runner; actual tool versions and hashes printed by workflow.
timeout -k 5s 120s cmake -S "$here" -B "$scratch/build-cpu" -G Ninja  -DCMAKE_TOOLCHAIN_FILE="$tool" -DANDROID_ABI=arm64-v8a -DANDROID_PLATFORM=android-28  -DANDROID_USE_LEGACY_TOOLCHAIN_FILE=ON -DANDROID_STL=c++_static -DCMAKE_BUILD_TYPE=Release -DCMAKE_POSITION_INDEPENDENT_CODE=ON  -DFETCHCONTENT_FULLY_DISCONNECTED=ON -DCMAKE_FIND_PACKAGE_NO_PACKAGE_REGISTRY=ON -DCMAKE_FIND_USE_PACKAGE_REGISTRY=OFF  -DSD_SOURCE="$scratch/upstream"
# CPU-only options must actually take effect, not merely appear on command line.
for k in SD_OPENCL GGML_OPENCL SD_RPC GGML_RPC SD_BUILD_EXAMPLES GGML_BACKEND_DL SD_WEBP SD_WEBM SD_CUDA GGML_CUDA SD_VULKAN GGML_VULKAN SD_METAL GGML_METAL SD_HIPBLAS GGML_HIP SD_SYCL GGML_SYCL SD_MUSA GGML_MUSA GGML_WEBGPU GGML_OPENVINO GGML_HEXAGON; do
 grep -Fx "$k:BOOL=OFF" "$scratch/build-cpu/CMakeCache.txt"
done
grep -Fx "GGML_CPU:BOOL=ON" "$scratch/build-cpu/CMakeCache.txt"
grep -Fx "BOB_ANDROID_C_API28:INTERNAL=1" "$scratch/build-cpu/CMakeCache.txt"
grep -Fx "BOB_ANDROID_CXX_API28:INTERNAL=1" "$scratch/build-cpu/CMakeCache.txt"
timeout -k 10s 1200s cmake --build "$scratch/build-cpu" --target bob-sd-probe --parallel 2
out="$scratch/build-cpu/bob-sd-probe"
"$readelf" -h -l -d -n "$out" > "$scratch/probe-cpu-elf.txt"
python3 "$here/verify_elf.py" "$out"
sha256sum "$out"
cat "$scratch/probe-cpu-elf.txt"
python3 "$here/check_sources.py" "$scratch"
test ! -e "$scratch/headers" && test ! -e "$scratch/loader"
printf 'PASS ARM64 CPU-only compile + static verification; no executable launch, no model\n'
