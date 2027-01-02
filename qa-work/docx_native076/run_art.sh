#!/usr/bin/env bash
set -euo pipefail
test "${BOB_DISPOSABLE_HISTORY:-}" = 1
test "${ANDROID_SERIAL:-}" = emulator-5554
test "$(adb get-serialno | tr -d '\r')" = emulator-5554
build="${1:?owned build}"
app="$build/QA-ONLY.apk";test -f "$app" && test -f "$build/art-test.apk"
remote=/data/local/tmp/bob-docx-pull076-owned
test "$(adb shell getprop ro.build.version.sdk | tr -d '\r')" = 35
names=(app.apk art-test.apk fixture-a.docx fixture-b.docx fixture-external.docx relation-internal.docx relation-external.docx locked-xml.tsv independent-xml.tsv independent-opc-xml.tsv)
adb shell test ! -e "$remote";adb shell test ! -L "$remote"
adb shell mkdir "$remote"
owned=1
cleanup(){
 prior=$?;trap - EXIT
 test "$owned" = 1 && test "$(adb get-serialno | tr -d '\r')" = emulator-5554
 test "$(adb shell readlink -f "$remote" | tr -d '\r')" = "$remote"
 for n in "${names[@]}";do adb shell test ! -L "$remote/$n";adb shell rm -f "$remote/$n";done
 adb shell rmdir "$remote"
 adb shell test ! -e "$remote"
 echo 'PASS exact owned ART fixture scratch absent' | tee result/native-runtime/art-cleanup.txt
 exit "$prior"
}
trap cleanup EXIT
test "$(adb shell readlink -f "$remote" | tr -d '\r')" = "$remote"
adb push "$app" "$remote/app.apk" >/dev/null
adb push "$build/art-test.apk" "$remote/art-test.apk" >/dev/null
for n in "${names[@]:2}";do adb push "qa-work/docx_native076/$n" "$remote/$n" >/dev/null;done
for n in "${names[@]}";do
 adb shell chmod 444 "$remote/$n"
 test "$(adb shell readlink -f "$remote/$n" | tr -d '\r')" = "$remote/$n"
 case "$n" in app.apk) local="$app";;art-test.apk) local="$build/art-test.apk";;*) local="qa-work/docx_native076/$n";;esac
 expected="$(sha256sum "$local" | awk '{print $1}')";actual="$(adb shell sha256sum "$remote/$n" | awk '{print $1}')";test "$actual" = "$expected"
done
adb shell cmd connectivity airplane-mode enable
adb shell svc wifi disable
adb shell svc data disable
test "$(adb shell settings get global airplane_mode_on | tr -d '\r')" = 1
set +e
timeout --kill-after=10s 120s adb shell "CLASSPATH=$remote/app.apk:$remote/art-test.apk app_process /system/bin pl.localagent.ai.TestDocxPullArt076 $remote" > "$build/art-raw.stdout" 2> "$build/art-raw.stderr"
rc=$?
set -e
printf 'ART_EXEC_EXIT %s\n' "$rc" | tee result/native-runtime/art-exit.txt
set +e
python3 - "$build/art-raw.stdout" "$build/art-raw.stderr" "$rc" <<'PYART' | tee result/native-runtime/art-proof.txt
import pathlib,re,sys
out,err=map(pathlib.Path,sys.argv[1:3])
assert out.stat().st_size<=65536 and err.stat().st_size<=65536
raw=out.read_text(encoding='utf-8',errors='strict')
lines=[x.strip() for x in raw.splitlines() if x.startswith(('PASS ART ','ART_'))]
success=['PASS ART native pull namespace on; docdecl/relaxed/validation off','PASS ART native XML 6 exact semantic texts/attributes and 29 hostile/malformed hold','ART_PULL fixture-a.docx EXACT_RECEIPT','ART_PULL fixture-b.docx EXACT_RECEIPT','ART_PULL fixture-external.docx HELD_PROFILE','ART_PULL relation-internal.docx EXACT_RECEIPT','ART_PULL relation-external.docx HELD_PROFILE','PASS ART exact 3 positive canonical DOCX receipts and 2 external relationship holds; no SAF claim']
# Only fixed assertions/case names/categories emitted. Raw stderr never emitted.
assert all(x in success or re.fullmatch(r'ART_PULL (?:fixture-a|fixture-b|relation-internal)\.docx HELD_(?:IO_OR_PROFILE|PULL|OTHER)',x) for x in lines)
for x in lines:print(x)
if sys.argv[3]!='0' or lines!=success:
 rawerr=err.read_text(encoding='utf-8',errors='strict')
 ids=set(re.findall(r'java\.lang\.AssertionError: ((?:C0[1-5]|H(?:0[1-9]|[12][0-9]|30))(?: lexical| parser)?)\s*$',rawerr,re.M))
 fixed=set(re.findall(r'java\.lang\.AssertionError: (observed parser modes|case counts|case format|fixture_sha|canonical receipt|hostile profile rejection|external relationship accepted|positive fixture refused|owned scratch|hex)\s*$',rawerr,re.M))
 categories=set(re.findall(r'(?m)^\s*(?:Caused by: |Exception in thread "[^"]+" )?(org\.xmlpull\.v1\.XmlPullParserException|java\.io\.IOException|java\.lang\.SecurityException|java\.lang\.IllegalArgumentException)(?::|\s|$)',rawerr))
 errors=ids|fixed|categories
 print('ART_PROFILE HOLD')
 print('ART_ERROR '+(next(iter(errors)) if len(errors)==1 else 'UNCLASSIFIED_OR_MULTIPLE'))
 raise SystemExit(1)
print('ART_PROFILE PASS')
PYART

primary_rc=${PIPESTATUS[0]}
set -e
printf 'ART_PRIMARY_ACCEPTANCE_EXIT %s\n' "$primary_rc" | tee result/native-runtime/art-primary-exit.txt
set +e
timeout --kill-after=10s 120s adb shell "CLASSPATH=$remote/app.apk:$remote/art-test.apk app_process /system/bin pl.localagent.ai.TestDocxIndependentPull076 $remote" > "$build/art-independent.stdout" 2> "$build/art-independent.stderr"
ind_rc=$?
set -e
printf 'ART_INDEPENDENT_EXEC_EXIT %s\n' "$ind_rc" | tee result/native-runtime/art-independent-exit.txt
set +e
python3 - "$build/art-independent.stdout" "$build/art-independent.stderr" "$ind_rc" <<'PYINDEPENDENT' | tee result/native-runtime/art-independent-proof.txt
import pathlib,re,sys
out,err=map(pathlib.Path,sys.argv[1:3])
assert out.stat().st_size<=65536 and err.stat().st_size<=65536
raw=out.read_text(encoding='utf-8',errors='strict')
lines=[x.strip() for x in raw.splitlines() if x.startswith(('PASS ART ','ART_'))]
a09=r'ART_INDEPENDENT A09 (?:ACCEPTED_EXACT_TEXT|HELD_COMPATIBILITY)'
r04=r'ART_INDEPENDENT R04 namespaces=513 reported_attrs=([0-9]{1,3}) ordinary_attrs=0 (ACCEPTED|HELD)'
done='PASS ART independent XML 8 exact semantics, 30 profile/strict/bounds holds, 2 empirical compatibility/resource observations'
op02='PASS ART independent OP02 valid long leading-zero numeric reference conservatively held; narrower compatibility'
assert all(re.fullmatch(a09,x) or re.fullmatch(r04,x) or x in (done,op02) for x in lines)
for x in lines:print(x)
valid=len(lines)==4 and re.fullmatch(a09,lines[0]) and re.fullmatch(r04,lines[1]) and lines[2:]==[done,op02]
if valid:
 m=re.fullmatch(r04,lines[1]);count=int(m[1]);valid=0<=count<=513 and (count<=512 or m[2]=='HELD')
if not valid or sys.argv[3]!='0':
 rawerr=err.read_text(encoding='utf-8',errors='strict')
 ids=set(re.findall(r'java\.lang\.AssertionError: ((?:A0[1-9]|B(?:0[1-9]|1[0-9]|2[0-7])|R0[1-4])(?: lexical| parser| modes| root start| counts| reported attributes| attribute cap)?)\s*$',rawerr,re.M))
 fixed=set(re.findall(r'java\.lang\.AssertionError: (independent owned scratch|independent format|independent counts|independent case id|independent semantic id|independent OPC count|independent OPC format|OP02 numeric compatibility hold|hex)\s*$',rawerr,re.M))
 categories=set(re.findall(r'(?m)^\s*(?:Caused by: |Exception in thread "[^"]+" )?(org\.xmlpull\.v1\.XmlPullParserException|java\.io\.IOException|java\.lang\.SecurityException|java\.lang\.IllegalArgumentException)(?::|\s|$)',rawerr))
 errors=ids|fixed|categories
 print('ART_INDEPENDENT_PROFILE HOLD')
 print('ART_INDEPENDENT_ERROR '+(next(iter(errors)) if len(errors)==1 else 'UNCLASSIFIED_OR_MULTIPLE'))
 raise SystemExit(1)
print('ART_INDEPENDENT_PROFILE PASS')
PYINDEPENDENT
independent_accept=${PIPESTATUS[0]}
set -e
test "$primary_rc" = 0
test "$independent_accept" = 0
