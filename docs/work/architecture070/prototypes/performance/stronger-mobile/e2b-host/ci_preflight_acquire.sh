#!/bin/bash
set -euo pipefail
umask 077
ulimit -c 0
cd "$(dirname "$0")"
model_url='https://huggingface.co/litert-community/gemma-4-E2B-it-litert-lm/resolve/c6a1202a829ddd234650c1adaebfa7215c935c8b/gemma-4-E2B-it.litertlm'
wheel_url='https://files.pythonhosted.org/packages/b8/47/c273b02d2f0bd97fc90707d18ed99918ade660f8d5d5a7a7142a25c6c223/litert_lm_api-0.21.0-py3-none-manylinux_2_27_x86_64.whl'
model='gemma-4-E2B-it.litertlm'
wheel='litert_lm_api-0.21.0-py3-none-manylinux_2_27_x86_64.whl'
verify(){ test "$(stat -c%s "$1")" = "$2"; printf '%s  %s\n' "$3" "$1" | sha256sum -c -; }
test ! -e "$model" && test ! -e "$wheel" && test ! -e deps
# Only genuine kernel-provided topology; no fake file, mount, privilege escalation.
python - <<'PY'
import os,sys,pathlib,platform,json,re,shutil
assert platform.machine()=='x86_64' and sys.version_info>=(3,11)
assert len(os.sched_getaffinity(0))>=4
r={'machine':platform.machine(),'python':platform.python_version(),'cpu_count':os.cpu_count(),'affinity':sorted(os.sched_getaffinity(0))}
for x in ('possible','present','online'):
 p=pathlib.Path('/sys/devices/system/cpu')/x
 s=p.read_text().strip()
 assert re.fullmatch(r'\d+(?:-\d+)?(?:,\d+(?:-\d+)?)*',s)
 r[x]=s
assert shutil.disk_usage('.').free>=5*1024**3
r['disk_free_bytes']=shutil.disk_usage('.').free
a=int(next(x.split()[1] for x in pathlib.Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')))*1024
assert a>=5*1024**3;r['mem_available_bytes']=a
pathlib.Path('runner-preflight.json').write_text(json.dumps(r,indent=2))
PY
# Small pinned official wheel first, no model yet.
curl --fail --location --proto '=https' --proto-redir '=https' --connect-timeout 20 --max-time 120 --max-filesize 31594965 -o "$wheel.part" "$wheel_url"
verify "$wheel.part" 31594965 abd1741a9236016f6d43d0ee64a5bc9e40752181021a314eaac48e2879656709
mv "$wheel.part" "$wheel"
python -m pip install --no-index --no-deps --target deps "$wheel"
# Import is insufficient because native library may lazy-load; force actual C library load
# and native log level setter, no model path and no generation.
timeout --kill-after=5s 45s python - <<'PY'
import sys,pathlib,json,importlib.metadata
root=pathlib.Path('.').resolve()
sys.path.insert(0,str(root/'deps'))
import litert_lm as rt
from litert_lm._ffi import _get_lib
assert pathlib.Path(rt.__file__).resolve().is_relative_to(root/'deps')
assert importlib.metadata.version('litert-lm-api')=='0.21.0'
assert _get_lib() is not None
rt.set_min_log_severity(rt.LogSeverity.ERROR)
assert not (root/'gemma-4-E2B-it.litertlm').exists()
pathlib.Path('native-preflight.json').write_text(json.dumps({'wheel':'0.21.0','actual_native_library_loaded':True,'native_api_called':True,'model_present':False},indent=2))
print('Native runtime preflight passed, no model downloaded or loaded')
PY
# Verify current exact public metadata before one model download.
python verify_model_meta.py
# One exact download only AFTER native and system preflight.
curl --fail --location --proto '=https' --proto-redir '=https' --connect-timeout 30 --max-time 1200 --max-filesize 2481831936 -o "$model.part" "$model_url"
verify "$model.part" 2481831936 3bbd6af6e175fec302cf1a0ebbbf13a0dd15a446215e20abec980042d9f27415
mv "$model.part" "$model"
printf 'Verified exact wheel and model; ready for bounded resource test.\n'
