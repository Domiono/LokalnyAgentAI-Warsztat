"""Test exact extracted shell polling, real subprocess statuses and timeout; no emulator."""
import base64,json,os,subprocess,tempfile,time
from pathlib import Path
q=Path(__file__).parent
source=(q/'run-emulator.sh').read_text();fn=source[source.index('wait_record() {'):source.index('# Capture before snapshot')]
with tempfile.TemporaryDirectory() as td:
 d=Path(td);key=d/'key';subprocess.run(['openssl','genpkey','-algorithm','EC','-pkeyopt','ec_paramgen_curve:prime256v1','-out',str(key)],check=True,capture_output=True)
 def b64(b):return base64.b64encode(b).decode()
 r={'kind':'ready','nonce':b64(b'x'*32),'client':[100,2,1000,10209,90000],'ownership':{'self':[101,2,1001,10209,91000],'supervisor':[102,101,1002,10209,3000],'child':[103,102,1003,10209,3000],'log':'supervisor-071-123.txt'},'started_service':True,'bind_calls':1,'initial_available_kb':2000000,'minimum_sampled_available_kb':1800000,'sampled_peak_kb':200000}
 raw=json.dumps(r).encode();sig=subprocess.check_output(['openssl','dgst','-sha256','-sign',str(key)],input=raw);pub=subprocess.check_output(['openssl','pkey','-in',str(key),'-pubout','-outform','DER'])
 good=d/'good';good.write_text(json.dumps({'payload':b64(raw),'signature':b64(sig),'public':b64(pub)}))
 (d/'adb').write_text('''#!/bin/bash
set -euo pipefail
n=$(cat "$COUNTER" 2>/dev/null || echo 0);n=$((n+1));printf '%s' "$n" >"$COUNTER"
if [[ "$MODE" = forever ]];then printf 'cat: files/last-ready071.json: No such file or directory\\n';exit 0;fi
case $n in
 1) printf 'cat: files/last-ready071.json: No such file or directory\\n';exit 0;;
 2) printf 'cat: files/last-ready071.json: No such file or directory\\n';exit 1;;
 3) printf '  \\n\\t';exit 0;;
 4) printf '{malformed';exit 0;;
 5) cat "$GOOD";exit 0;;
 *) exit 99;;
esac
''');(d/'adb').chmod(0o755)
 env={**os.environ,'PATH':str(d)+os.pathsep+os.environ['PATH'],'COUNTER':str(d/'counter'),'GOOD':str(good),'MODE':'sequence'}
 out=d/'out';r=subprocess.run(['bash','-c',fn+'\nwait_record last-ready071.json "$1" ready','bash',str(out)],cwd=q,env=env,timeout=30)
 assert r.returncode==0 and out.read_bytes()==good.read_bytes() and (d/'counter').read_text()=='5'
 assert (d/'out.poll-last.txt').read_text()=='{malformed'
 env['MODE']='forever';(d/'counter').unlink();out2=d/'deadline'
 t=time.monotonic();r=subprocess.run(['bash','-c',fn+'\nwait_record last-ready071.json "$1" ready','bash',str(out2)],cwd=q,env=env,timeout=33);elapsed=time.monotonic()-t
 assert r.returncode==1 and not out2.exists() and not (d/'deadline.tmp').exists() and 23<=elapsed<=29 and int((d/'counter').read_text())>2
 assert (d/'deadline.poll-last.txt').read_text()=='cat: files/last-ready071.json: No such file or directory\n'
 print('PASS exact shell poll: zero/nonzero remote error, whitespace, malformed held; fifth signed record accepted exact; persistent invalid exited HOLD in %.2fs with no receipt'%elapsed)
