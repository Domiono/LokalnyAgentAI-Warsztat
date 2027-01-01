#!/usr/bin/env bash
# Inert local packaging of exact test-only app. No install/CI/network/user key.
set -euo pipefail
[[ $# == 6 ]] || { echo 'usage: build_native_gate071.sh stage07 answerability-dir saf-dir android-35.jar build-tools36 output-dir' >&2; exit 64; }
HERE=$(cd -- "$(dirname -- "$0")" && pwd)
S=$(realpath "$1"); A=$(realpath "$2"); F=$(realpath "$3"); AJ=$(realpath "$4"); BT=$(realpath "$5")
OUT=$(realpath -m "$6"); [[ ! -e "$OUT" ]] || { echo 'refuse existing output directory' >&2; exit 65; }
python - "$HERE" "$S" "$A" "$F" "$AJ" "$BT" <<'PY'
import sys,hashlib
from pathlib import Path
H,S,A,F,AJ,BT=map(Path,sys.argv[1:]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
root=S/'bob-android/src';rows=[(p.relative_to(root).as_posix(),sha(p)) for p in sorted(root.rglob('*.java'))];assert len(rows)==677 and hashlib.sha256(''.join(f'{n}\t{h}\n' for n,h in rows).encode()).hexdigest()=='6613f132a476b495f3fcf8f2e007c231f25f4f6a472eaad6ee73dcc2d0f88ce0', 'exact source precondition'
checks={H/'SafGateActivity071.java':'200912441cb8d755f0068ebe80893e9988595f04fc47b03e38eadba049c10773',H/'AndroidManifest.xml':'963fc7fd39a441b6ec754e3aed1acd7859b40ea16226c67381386f99f7e767b1',H/'assets/root-locked.json':'185d10367f150d365b5f9262327ae1ee644872b9010de735ca052e24f23488ef',H/'run_native_gate071.py':'96f50f6987f9c1dcec929a0ed814a7695ebb4c5f942e23aecfa33d50611f8ea3',A/'Answerability071.java':'b40690285262abf01315788a9892ec4003f99f0fc2dbc9a8cff10d17ed17a78e',F/'AnswerabilitySaf071.java':'ab9f9ae6f6ddcbb7284864f722ce682e27684e31e20d3d18febe98b8f3782374',F/'AndroidAnswerabilitySaf071.java':'827466efd69c7cf8458d60138c8594d8bf83e38e7c074a135563d7daa301fb69',AJ:'4566663c3876e022b4fa4ced8c8697c4ab1688267f090114fd92d027b32e619b',S/'bob-android/vendor/jsoup-1.24.1.jar':'fabbb4aaf7fb5340aed0613826ecd110427999d765d8e0367cedde2950d7097c',BT/'d8':'b773a721be3d4988dea9660815a9e441b76100e5b0f5c72b5893cfadadc76c6f',BT/'aapt2':'1a6a396b9cd071f7040071fdd108718cb98c3c9f4960044f373b288993d19eb7',BT/'apksigner':'b47549e373b895ce6ca620d0c7887e674d9615ffa837a86ac601dcfd04adb0f0',BT/'zipalign':'c5f559e946de5a9e7d58792181db20383b228877812136bc469d97ae00a43b0a',BT/'lib/d8.jar':'4097ff9c46c185c6e7214da7fe9b1befb5adeea5cc9ca349270e0249904f9240',BT/'lib/apksigner.jar':'3716d9311e55d2b0918a2fd9d54ba9e406c5f6abeea700b287f11259bc163dec',BT/'source.properties':'7dee6632e9ad6cb111da2bb99d747211e27927061b1276d040bb1d71fded5ebb'}
for p,h in checks.items():assert p.is_file() and sha(p)==h, 'exact input mismatch '+p.name
print('PASS exact 677-source digest, adapter/harness/assets and SDK35/build-tools36 input hashes')
PY
mkdir -p "$OUT/classes" "$OUT/dex"
J="$S/bob-android/vendor/jsoup-1.24.1.jar"
if command -v javac >/dev/null 2>&1; then JAVAC=(javac); else JAVAC=(java -m jdk.compiler/com.sun.tools.javac.Main); fi
"${JAVAC[@]}" -encoding UTF-8 -source 8 -target 8 -cp "$AJ:$J" -sourcepath "$S/bob-android/src" -d "$OUT/classes" "$HERE/SafGateActivity071.java" "$A/Answerability071.java" "$F/AnswerabilitySaf071.java" "$F/AndroidAnswerabilitySaf071.java"
[[ ! -e "$OUT/classes/pl/localagent/ai/MainActivity.class" ]] || { echo 'product activity unexpectedly compiled' >&2; exit 66; }
mapfile -d '' CLASSFILES < <(find "$OUT/classes" -name '*.class' -print0 | sort -z)
"$BT/d8" --min-api 28 --lib "$AJ" --output "$OUT/dex" "${CLASSFILES[@]}" "$J"
"$BT/aapt2" link -I "$AJ" --manifest "$HERE/AndroidManifest.xml" -o "$OUT/unsigned.apk" -A "$HERE/assets"
(cd "$OUT/dex" && zip -q -0 ../unsigned.apk classes*.dex)
"$BT/zipalign" -f 4 "$OUT/unsigned.apk" "$OUT/aligned.apk"
KEYDIR=$(mktemp -d); trap 'rm -rf -- "$KEYDIR"' EXIT
PASS=$(python -c 'import secrets;print(secrets.token_hex(24))')
keytool -genkeypair -keystore "$KEYDIR/qa.p12" -storetype PKCS12 -storepass "$PASS" -keypass "$PASS" -alias disposable-qa -keyalg RSA -keysize 2048 -validity 2 -dname 'CN=Bob SAF Disposable QA' -noprompt >/dev/null 2>&1
"$BT/apksigner" sign --ks "$KEYDIR/qa.p12" --ks-pass "pass:$PASS" --ks-key-alias disposable-qa --out "$OUT/safqa071.apk" "$OUT/aligned.apk"
unset PASS
"$BT/apksigner" verify --verbose --print-certs "$OUT/safqa071.apk" > "$OUT/signature.log"
"$BT/aapt2" dump badging "$OUT/safqa071.apk" > "$OUT/badging.log"
python - "$OUT/badging.log" <<'PY'
import sys
from pathlib import Path
s=Path(sys.argv[1]).read_text();assert "package: name='pl.bob.safqa071'" in s and "minSdkVersion:'28'" in s and "targetSdkVersion:'35'" in s and "launchable-activity: name='pl.localagent.ai.SafGateActivity071'" in s and 'uses-permission:' not in s
print('PASS standalone QA manifest no requested permissions, API35 target, exact QA Activity')
PY
sha256sum "$OUT/safqa071.apk"
