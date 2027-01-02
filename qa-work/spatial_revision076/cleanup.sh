guest_identity(){
 local name; name="$(timeout 20 "$adb" -s "$serial" emu avd name | tr -d '\r')" || return 1
 test "$name" = "$(printf 'bobspatialrevisionqa\nOK')"
}
guest_stopped(){
 local devices processes;devices="$(timeout 10 "$adb" devices)" || return 2;processes="$(ps -eo pgid=,stat=)" || return 2
 if printf '%s\n' "$devices" | awk -v target="$serial" 'NR>1 && $1==target{found=1} END{exit !found}'; then return 1;fi
 if printf '%s\n' "$processes" | awk -v target="$ep" '$1==target && $2 !~ /^Z/{found=1} END{exit !found}';then return 1;fi
 if kill -0 "$ep" 2>/dev/null;then return 1;fi;return 0
}
cleanup_guest(){
 local prior=$? code=0 stopped=0 test_status=0;trap - EXIT
 if [ "$owned" != 1 ] || [ "$serial" != emulator-5554 ] || [ "${ANDROID_SERIAL:-}" != "$serial" ] || [ "$ANDROID_USER_HOME" != "$scratch/android-user" ] || [ "$ANDROID_AVD_HOME" != "$scratch/android-avd" ];then code=1
 elif guest_stopped;then stopped=1
 elif guest_identity && ps -eo pgid=,stat= | awk -v target="$ep" '$1==target && $2 !~ /^Z/{found=1} END{exit !found}';then timeout 20 "$adb" -s "$serial" emu kill || code=1
 else code=1;fi
 if [ "$code" = 0 ] && [ "$stopped" = 0 ];then for i in $(seq 1 60);do if guest_stopped;then stopped=1;break;else test_status=$?;fi;if [ "$test_status" != 1 ];then code=1;break;fi;sleep 1;done;fi
 if [ "$stopped" != 1 ];then code=1;fi
 if [ "$code" = 0 ];then wait "$ep" || code=1;fi
 if [ "$code" = 0 ] && guest_stopped && [ "$ANDROID_USER_HOME" = "$scratch/android-user" ] && [ "$ANDROID_AVD_HOME" = "$scratch/android-avd" ];then rm -rf -- "$ANDROID_USER_HOME" "$ANDROID_AVD_HOME" || code=1
 else code=1;fi
 if [ "$code" = 0 ];then test ! -e "$ANDROID_USER_HOME" && test ! -e "$ANDROID_AVD_HOME" && printf 'PASS exact owned emulator reaped\n' > "$scratch/guest-reaped" && cp "$scratch/guest-reaped" "$proof/cleanup.txt" || code=1;fi
 if [ "$prior" != 0 ];then exit "$prior";fi;exit "$code"
}
