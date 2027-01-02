#!/usr/bin/env bash
set -euo pipefail
test "${BOB_DISPOSABLE_HISTORY:-}" = 1
test "${ANDROID_SERIAL:-}" = emulator-5554
test "$(adb get-serialno | tr -d '\r')" = emulator-5554
build="${1:?owned build}"
app="$build/QA-ONLY.apk";test -f "$app" && test -f "$build/art-test.apk"
remote=/data/local/tmp/bob-docx-art076-owned
test "$(adb shell getprop ro.build.version.sdk | tr -d '\r')" = 35
adb shell test ! -e "$remote";adb shell test ! -L "$remote"
adb shell mkdir "$remote"
owned=1
cleanup(){
 prior=$?;trap - EXIT
 test "$owned" = 1 && test "$(adb get-serialno | tr -d '\r')" = emulator-5554
 test "$(adb shell readlink -f "$remote" | tr -d '\r')" = "$remote"
 for n in app.apk art-test.apk fixture-a.docx fixture-b.docx fixture-external.docx;do
   adb shell test ! -L "$remote/$n"
   adb shell rm -f "$remote/$n"
 done
 adb shell rmdir "$remote"
 adb shell test ! -e "$remote"
 echo 'PASS exact owned ART fixture scratch absent' | tee result/native-runtime/art-cleanup.txt
 exit "$prior"
}
trap cleanup EXIT
test "$(adb shell readlink -f "$remote" | tr -d '\r')" = "$remote"
adb push "$app" "$remote/app.apk" >/dev/null
adb push "$build/art-test.apk" "$remote/art-test.apk" >/dev/null
for n in a b external;do adb push "qa-work/docx_native076/fixture-$n.docx" "$remote/fixture-$n.docx" >/dev/null;done
adb shell chmod 444 "$remote/app.apk" "$remote/art-test.apk" "$remote/fixture-a.docx" "$remote/fixture-b.docx" "$remote/fixture-external.docx"
for pair in "app.apk:$app" "art-test.apk:$build/art-test.apk" "fixture-a.docx:qa-work/docx_native076/fixture-a.docx" "fixture-b.docx:qa-work/docx_native076/fixture-b.docx" "fixture-external.docx:qa-work/docx_native076/fixture-external.docx";do
 name="${pair%%:*}";local="${pair#*:}";actual="$(adb shell sha256sum "$remote/$name" | awk '{print $1}')";expected="$(sha256sum "$local" | awk '{print $1}')";test "$actual" = "$expected"
done
adb shell cmd connectivity airplane-mode enable
adb shell svc wifi disable
adb shell svc data disable
test "$(adb shell settings get global airplane_mode_on | tr -d '\r')" = 1
set +e
timeout --kill-after=10s 120s adb shell "CLASSPATH=$remote/app.apk:$remote/art-test.apk app_process /system/bin pl.localagent.ai.TestDocxArt076 $remote" > "$build/art-raw.stdout" 2> "$build/art-raw.stderr"
rc=$?
set -e
printf 'ART_EXEC_EXIT %s\n' "$rc" | tee result/native-runtime/art-exit.txt
python3 - "$build/art-raw.stdout" "$rc" <<'PYART' | tee result/native-runtime/art-proof.txt
import pathlib,re,sys
p=pathlib.Path(sys.argv[1]);assert p.stat().st_size<=65536
raw=p.read_text(encoding='utf-8',errors='strict')
lines=[x.strip() for x in raw.splitlines() if x.startswith('ART_')]
# Only fixed synthetic case identifiers/categories or exact 64-hex digest, never raw exception.
pattern=r'(?:ART_FACTORY (?:ANDROID_HARMONY|OTHER)|ART_FLAG (?:general|parameter) (?:FALSE_VERIFIED|UNEXPECTED_TRUE|UNSUPPORTED|PARSER_CONFIGURATION|SAX|SECURITY|IO_OR_PROFILE|ARGUMENT|OTHER)|ART_XML (?:safe|doctype|entity|external) (?:PARSED|UNEXPECTED_ACCEPT|HELD_(?:PARSER_CONFIGURATION|SAX|SECURITY|IO_OR_PROFILE|ARGUMENT|OTHER))|ART_FIXTURE (?:A|B|external) (?:(?:EXACT_RECEIPT|UNEXPECTED_ACCEPT) [a-f0-9]{64}|HELD_(?:PARSER_CONFIGURATION|SAX|SECURITY|IO_OR_PROFILE|ARGUMENT|OTHER))|ART_DIAGNOSTIC_COMPLETE)'
assert all(re.fullmatch(pattern,x) for x in lines)
for x in lines:print(x)
keys=[tuple(x.split()[:2]) if x.startswith(('ART_FLAG','ART_XML','ART_FIXTURE')) else (x.split()[0],) for x in lines]
expected=[('ART_FACTORY',),('ART_FLAG','general'),('ART_FLAG','parameter'),*[('ART_XML',x) for x in ('safe','doctype','entity','external')],*[('ART_FIXTURE',x) for x in ('A','B','external')],('ART_DIAGNOSTIC_COMPLETE',)]
assert sys.argv[2]=='0' and keys==expected
# Diagnostic completion is not parser success; exact output retained either way.
good='ART_FLAG general FALSE_VERIFIED' in lines and 'ART_FLAG parameter FALSE_VERIFIED' in lines and all(any(x.startswith('ART_FIXTURE '+k+' EXACT_RECEIPT ') for x in lines) for k in ('A','B')) and 'ART_XML safe PARSED' in lines and all(any(x.startswith('ART_XML '+k+' HELD_') for x in lines) for k in ('doctype','entity','external')) and any(x.startswith('ART_FIXTURE external HELD_') for x in lines)
print('ART_PROFILE '+('PASS' if good else 'HOLD'))
PYART
