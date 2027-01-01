#!/bin/bash
# INERT proposal only; exact branch/source gate belongs to workflow.
set -euo pipefail
export LC_ALL=C
test "$#" = 2
src=$1
run_id=$2
[[ "$run_id" =~ ^[0-9]{1,18}$ ]]
unit="lfm26-$run_id"
cg=/sys/fs/cgroup
# No writes before verified preflight. Existing controllers must already be enabled.
test -f "$cg/cgroup.controllers"
grep -qw memory "$cg/cgroup.controllers"
for d in "$cg" "$cg/system.slice"; do
  grep -qw memory "$d/cgroup.subtree_control"
  test -r "$d/cgroup.subtree_control"
  # Fail closed if launching a new delegated unit could enable another
  # available controller in a shared ancestor. Do not repair this condition.
  test "$(tr ' ' '\n' < "$d/cgroup.controllers" | sed '/^$/d' | sort -u)" = "$(tr ' ' '\n' < "$d/cgroup.subtree_control" | sed '/^$/d' | sort -u)"
done
test "$(awk '/^MemAvailable:/{print $2}' /proc/meminfo)" -ge 4718592
command -v bwrap >/dev/null
command -v systemd-run >/dev/null
test "$(systemd --version | awk 'NR==1{print $2}')" -ge 254
/usr/bin/python3 -I -c 'import sys,os,tarfile; assert sys.version_info >= (3,12) and hasattr(os,"pidfd_open") and hasattr(tarfile,"data_filter")'
test ! -e "$cg/system.slice/$unit.service"
test ! -e "/run/$unit"
snapshot=$(/usr/bin/python3 -I -c 'import json,pathlib; p=pathlib.Path("/sys/fs/cgroup"); print(json.dumps({str(d.relative_to(p)):sorted((d/"cgroup.subtree_control").read_text().split()) for d in (p,p/"system.slice")}))')
# Copy exact verified synthetic harness into a new root-owned directory, world read-only for a dynamic non-root service UID.
input=$(sudo mktemp -d /run/lfm26-input-XXXXXXXX)
cleanup(){
  # Stop only this uniquely named transient service if still present; KillMode=control-group.
  if systemctl is-active --quiet "$unit.service"; then sudo systemctl stop "$unit.service" || true; fi
  if test -d "$cg/system.slice/$unit.service"; then
    echo 'LFM26: HOLD service cgroup still exists; do not claim clean'; return 1
  fi
  sudo rm -rf -- "$input"
}
trap cleanup EXIT
for n in runner.py worker.py blind.json schema.json system.txt host_entry.py; do
  test -f "$src/$n" && test ! -L "$src/$n"
  sudo install -m 0444 -- "$src/$n" "$input/$n"
done
sudo chmod 0555 "$input"
# Service manager creates a new dedicated subtree. Do not write to root/shared ancestor cgroups.
# DynamicUser and runtime directory disappear after termination. No global setting changes.
set +e
sudo systemd-run --unit="$unit" --wait --pipe --collect --quiet   --property=Type=exec --property=Slice=system.slice   --property=Delegate=memory --property=DelegateSubgroup=supervisor   --property=DynamicUser=yes --property=RuntimeDirectory="$unit"   --property=RuntimeDirectoryMode=0700 --property=RuntimeDirectoryPreserve=no   --property=ProtectHome=yes --property=PrivateTmp=yes --property=NoNewPrivileges=yes   --property=KillMode=control-group --property=RuntimeMaxSec=2800   --property=LimitCORE=0 --property=TasksMax=infinity --property=CPUAccounting=no   --property=IOAccounting=no   /usr/bin/python3 -I "$input/host_entry.py" "$unit" "$input" "$snapshot" </dev/null
rc=$?
set -e
# No retry. Confirm unique service cgroup & automatic runtime storage cleared.
for _ in $(seq 1 50); do
  if test ! -e "$cg/system.slice/$unit.service" && test ! -e "/run/$unit"; then break; fi
  sleep .2
done
test ! -e "$cg/system.slice/$unit.service"
test ! -e "/run/$unit"
after=$(/usr/bin/python3 -I -c 'import json,pathlib; p=pathlib.Path("/sys/fs/cgroup"); print(json.dumps({str(d.relative_to(p)):sorted((d/"cgroup.subtree_control").read_text().split()) for d in (p,p/"system.slice")}))')
test "$snapshot" = "$after"
echo 'LFM26: SERVICE_AND_RUNTIME_REMOVED'
exit "$rc"
