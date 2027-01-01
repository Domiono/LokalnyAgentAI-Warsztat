#!/usr/bin/env bash
# Disposable x86_64 API35 QA APK only. No release key or model weights.
set -euo pipefail
umask 077
here=$(cd -- "$(dirname -- "$0")" && pwd)
scratch=$(realpath -- "$1");sdk=$(realpath -- "$2");worker="$scratch/build/emulator-x64/bob-litert-qa";runtime="$scratch/litert-aar/jni/x86_64/libLiteRt.so";fixture="$scratch/build/model.tflite"
sdkjar="$sdk/platforms/android-35/android.jar";bt="$sdk/build-tools/36.0.0";adb="$sdk/platform-tools/adb";package=pl.bob.litertqa071
python3 "$here/verify_elf.py" "$worker" emulator-x64 worker
python3 "$here/verify_elf.py" "$runtime" emulator-x64 runtime
python3 "$here/verify_arithmetic.py" "$fixture"
device=$("$adb" devices | awk '/^emulator-[0-9]+[[:space:]]+device$/{print $1}')
[[ "$device" =~ ^emulator-[0-9]+$ ]];test "$("$adb" devices | awk 'NR>1 && NF>=2{n++} END{print n+0}')" = 1
d=("$adb" -s "$device")
test "$("${d[@]}" shell getprop ro.kernel.qemu | tr -d '\r')" = 1
test "$("${d[@]}" shell getprop ro.build.version.sdk | tr -d '\r')" = 35
test "$("${d[@]}" shell getprop ro.product.cpu.abi | tr -d '\r')" = x86_64
test -z "$("${d[@]}" shell pm list packages "$package" | tr -d '\r')"
qa="$scratch/apkqa";mkdir -m 700 "$qa" "$qa/classes" "$qa/dex"
cp "$here/TestActivity.java.proposal" "$qa/TestActivity.java";cp "$here/AndroidManifest.xml.proposal" "$qa/AndroidManifest.xml"
javac -source 8 -target 8 -cp "$sdkjar" -d "$qa/classes" "$qa/TestActivity.java"
mapfile -t classes < <(find "$qa/classes" -type f -name '*.class' | sort)
test "${#classes[@]}" = 1
"$bt/d8" --min-api 35 --lib "$sdkjar" --output "$qa/dex" "${classes[@]}"
"$bt/aapt2" link -I "$sdkjar" --manifest "$qa/AndroidManifest.xml" -o "$qa/unsigned.apk"
python3 - "$qa" "$scratch" "$worker" "$runtime" "$fixture" <<'PY'
import pathlib,sys,zipfile,hashlib
q,s,w,r,f=map(pathlib.Path,sys.argv[1:]);payload={'classes.dex':q/'dex/classes.dex','lib/x86_64/libbob-litert-qa.so':w,'lib/x86_64/libLiteRt.so':r,'assets/model.tflite':f,'assets/licenses/LiteRT-LICENSE':s/'litert-aar/LICENSE','assets/licenses/THIRD_PARTY_NOTICE.txt':s/'litert-aar/THIRD_PARTY_NOTICE.txt','assets/licenses/SDK-SOURCE-LICENSE':s/'sdk-source-LICENSE'}
with zipfile.ZipFile(q/'unsigned.apk','a') as z:
 for n,p in payload.items():z.write(p,n,compress_type=zipfile.ZIP_STORED)
with zipfile.ZipFile(q/'unsigned.apk') as z:
 assert z.testzip() is None and {n for n in z.namelist() if n.startswith('lib/')}=={'lib/x86_64/libbob-litert-qa.so','lib/x86_64/libLiteRt.so'}
 for n,p in payload.items():assert z.read(n)==p.read_bytes()
PY
"$bt/zipalign" -P 16 -f 4 "$qa/unsigned.apk" "$qa/aligned.apk"
# Private ephemeral synthetic QA-only signing key.
export BOB_TEST_KEY_PASSWORD;BOB_TEST_KEY_PASSWORD=$(python3 -c 'import secrets;print(secrets.token_hex(24))')
keytool -genkeypair -keystore "$qa/test-only.p12" -storetype PKCS12 -storepass:env BOB_TEST_KEY_PASSWORD -keypass:env BOB_TEST_KEY_PASSWORD -alias bob_test_only -keyalg RSA -keysize 2048 -validity 1 -dname 'CN=Bob Disposable QA' >/dev/null 2>&1
"$bt/apksigner" sign --ks "$qa/test-only.p12" --ks-pass env:BOB_TEST_KEY_PASSWORD --key-pass env:BOB_TEST_KEY_PASSWORD --out "$qa/test.apk" "$qa/aligned.apk"
unset BOB_TEST_KEY_PASSWORD
"$bt/apksigner" verify --verbose "$qa/test.apk"
"$bt/zipalign" -c -P 16 -v 4 "$qa/test.apk"
"$bt/aapt2" dump permissions "$qa/test.apk" | tee "$qa/permissions.txt"
if grep -E 'uses-permission' "$qa/permissions.txt"; then exit 1;fi
python3 - "$qa/test.apk" "$scratch" "$worker" "$runtime" "$fixture" <<'PY'
import pathlib,sys,zipfile
apk,s,w,r,f=map(pathlib.Path,sys.argv[1:]);payload={'lib/x86_64/libbob-litert-qa.so':w,'lib/x86_64/libLiteRt.so':r,'assets/model.tflite':f,'assets/licenses/LiteRT-LICENSE':s/'litert-aar/LICENSE','assets/licenses/THIRD_PARTY_NOTICE.txt':s/'litert-aar/THIRD_PARTY_NOTICE.txt','assets/licenses/SDK-SOURCE-LICENSE':s/'sdk-source-LICENSE'}
with zipfile.ZipFile(apk) as z:
 assert z.testzip() is None and {n for n in z.namelist() if n.startswith('lib/')}=={'lib/x86_64/libbob-litert-qa.so','lib/x86_64/libLiteRt.so'}
 for n,p in payload.items():assert z.read(n)==p.read_bytes()
print('PASS exact signed APK JNI closure and fixture/license bytes')
PY
hash=$(sha256sum "$worker"|cut -d' ' -f1);bytes=$(stat -c%s "$worker")
"${d[@]}" install --no-incremental "$qa/test.apk"
cleanup_native(){
 rc=$?;set +e
 if [[ "$rc" != 0 ]];then
   echo 'HOLD actual native QA failure; bounded owned package diagnostics'
   "${d[@]}" logcat -d -t 100 -s BobLiteRtQA071:I '*:S' | tail -100
   "${d[@]}" logcat -d -t 60 -s AndroidRuntime:E '*:S' | grep -E 'pl\.bob\.litertqa071|FATAL EXCEPTION|Process:' | tail -20
 fi
 "${d[@]}" uninstall "$package" >/dev/null 2>&1 || true
 return "$rc"
}
trap cleanup_native EXIT
"${d[@]}" logcat -c
start=$("${d[@]}" shell am start -W -n "$package/.TestActivity" | tr -d '\r');printf '%s\n' "$start";grep -Fx 'Status: ok' <<<"$start"
proof="$qa/proof.txt";present=0;last=0
for _ in $(seq 1 60);do
 set +e
 "${d[@]}" shell run-as "$package" test -f files/proof.txt >/dev/null 2>&1;last=$?
 set -e
 if [[ "$last" = 0 ]];then
  length=$("${d[@]}" shell run-as "$package" wc -c files/proof.txt | tr -d '\r' | awk '{print $1}')
  [[ "$length" =~ ^[0-9]+$ && "$length" -ge 1 && "$length" -le 4096 ]]
  "${d[@]}" exec-out run-as "$package" cat files/proof.txt > "$proof"
  test "$(stat -c%s "$proof")" = "$length";present=1;break
 fi
 sleep 2
done
printf 'run-as proof present=%s last_status=%s\n' "$present" "$last"
test "$present" = 1
cat "$proof"
python3 "$here/verify_native_proof.py" "$proof" "$hash" "$bytes"
"${d[@]}" logcat -d -t 100 -s BobLiteRtQA071:I '*:S' | grep -E 'child_(start|exit|stage|timeout)|PASS permissionless' | tail -30
"${d[@]}" uninstall "$package";test -z "$("${d[@]}" shell pm list packages "$package" | tr -d '\r')";trap - EXIT
echo 'PASS actual x86_64 API35 CPU LiteRT no-trained-weight model/resize/invoke/read plus strict invalid loader proof; no image inference'
