guest_identity() {
  local name
  name="$(timeout 20 adb -s "$serial" emu avd name | tr -d '\r')" || return 1
  test "$name" = "$(printf 'bobforegroundqa\nOK')"
}
guest_stopped() {
  local devices processes
  devices="$(timeout 10 adb devices)" || return 2
  processes="$(ps -eo pgid=,stat=)" || return 2
  if printf '%s\n' "$devices" | awk -v target="$serial" 'NR>1 && $1==target{found=1} END{exit !found}'; then return 1; fi
  if printf '%s\n' "$processes" | awk -v target="$ep" '$1==target && $2 !~ /^Z/{found=1} END{exit !found}'; then return 1; fi
  if kill -0 "$ep" 2>/dev/null; then return 1; fi
  return 0
}
cleanup_guest() {
  local prior=$? code=0 requested=0 stopped=0 wait_status=0 test_status=0
  trap - EXIT
  if [ "$owned" != 1 ] || [ "$serial" != emulator-5554 ] || [ "${ANDROID_SERIAL:-}" != "$serial" ] || [ "$ANDROID_USER_HOME" != "$RUNNER_TEMP/bob-foreground-android-user" ] || [ "$ANDROID_AVD_HOME" != "$RUNNER_TEMP/bob-foreground-android-avd" ]; then
    echo 'HOLD: no confirmed owned emulator process group' >&2
    code=1
  elif guest_stopped; then
    stopped=1
  elif guest_identity && ps -eo pgid=,stat= | awk -v target="$ep" '$1==target && $2 !~ /^Z/{found=1} END{exit !found}'; then
    # This is the exact launched serial and AVD, never bare adb emu kill.
    if timeout 20 adb -s "$serial" emu kill; then requested=1; else code=1; fi
  else
    echo 'HOLD: own emulator identity unavailable; no unscoped kill' >&2
    code=1
  fi
  if [ "$code" = 0 ] && [ "$stopped" = 0 ]; then
    for i in $(seq 1 60); do
      if guest_stopped; then stopped=1; break; else test_status=$?; fi
      if [ "$test_status" != 1 ]; then code=1; break; fi
      sleep 1
    done
  fi
  if [ "$stopped" != 1 ]; then code=1; fi
  if [ "$code" = 0 ]; then
    # Reap the exact launched child. Accept a reported SIGTERM only
    # after the scoped graceful emu kill was acknowledged and exit verified.
    if wait "$ep"; then wait_status=0; else wait_status=$?; fi
    if [ "$wait_status" != 0 ] && { [ "$wait_status" != 143 ] || [ "$requested" != 1 ]; }; then code=1; fi
  fi
  if ! tail -100 "$RUNNER_TEMP/foreground-emulator.log" > "$proof/emulator.log"; then code=1; fi
  if [ "$code" = 0 ]; then
    if [ "$ANDROID_USER_HOME" != "$RUNNER_TEMP/bob-foreground-android-user" ] || [ "$ANDROID_AVD_HOME" != "$RUNNER_TEMP/bob-foreground-android-avd" ]; then code=1
    elif ! guest_stopped; then code=1
    elif ! rm -rf -- "$ANDROID_USER_HOME" "$ANDROID_AVD_HOME"; then code=1
    elif [ -e "$ANDROID_USER_HOME" ] || [ -L "$ANDROID_USER_HOME" ] || [ -e "$ANDROID_AVD_HOME" ] || [ -L "$ANDROID_AVD_HOME" ]; then code=1
    fi
  fi
  if [ "$code" = 0 ]; then
    printf 'PASS exact own emulator serial %s process group %s exited and reaped (wait=%s), disposable guest paths absent\n' "$serial" "$ep" "$wait_status" > "$proof/android-runtime.log"
    cat "$proof/android-runtime.log"
  else
    echo 'HOLD: scoped emulator cleanup not confirmed' >&2
  fi
  if [ "$prior" != 0 ]; then exit "$prior"; fi
  exit "$code"
}
