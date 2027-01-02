"""INERT future authorized disposable x86 Android API35 gate, never user phone.
Requires exact locally generated QA APK and host proof. No arbitrary commands.
"""
import argparse,hashlib,json,os,re,subprocess,time,xml.etree.ElementTree as ET
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('--serial',required=True);p.add_argument('--apk',type=Path,required=True);p.add_argument('--proof',type=Path,required=True);p.add_argument('--result',type=Path,required=True);a=p.parse_args()
assert os.getenv('BOB_ECJ433074_DISPOSABLE')=='1' and re.fullmatch(r'emulator-[0-9]{4,6}',a.serial)
data=json.loads(a.proof.read_text());assert data['status']=='PASS_HOST_STATIC_NATIVE_PROBE_BUILD_ONLY' and data['native_APK_retained_for_authorized_emulator'] is True and not a.result.exists()
assert hashlib.sha256(a.apk.read_bytes()).hexdigest()==data['probe']['sha256']
pkg='pl.bob.ecjcoreqa';remote='/sdcard/bob-ecjcoreqa074-window.xml'
def adb(*args,timeout=30,ok=True):
 r=subprocess.run(['adb','-s',a.serial,*map(str,args)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=timeout)
 if ok:assert r.returncode==0,(args[0],r.returncode,r.stdout[:400])
 return r.stdout
assert adb('shell','getprop','ro.kernel.qemu').strip()==b'1'
assert adb('shell','getprop','ro.product.cpu.abi').strip()==b'x86_64'
assert adb('shell','getprop','ro.build.version.sdk').strip()==b'35'
assert not any(x.startswith(b'package:') for x in adb('shell','pm','path',pkg,ok=False).splitlines()), 'do not overwrite installed app'
# Only in ephemeral emulator, no real device; generated app itself has no INTERNET permission.
adb('shell','svc','wifi','disable');adb('shell','svc','data','disable')
start=time.monotonic();installed=False;last=[];samples=[];result={'status':'HOLD'}
def ui():
 adb('shell','uiautomator','dump',remote)
 raw=adb('shell','cat',remote);assert len(raw)<2*1024*1024
 return ET.fromstring(raw)
def own(root):
 return [n.attrib for n in root.iter('node') if n.attrib.get('package')==pkg]
def wait_for(predicate,seconds):
 deadline=time.monotonic()+seconds
 while time.monotonic()<deadline:
  rows=own(ui());last[:]=[r['text'] for r in rows if r.get('text')]
  if any(t.startswith('HOLD ') for t in last):raise RuntimeError('observed native HOLD')
  hit=predicate(rows)
  if hit is not None:return hit
  time.sleep(0.5)
 raise TimeoutError('fixed UI state not observed')
try:
 assert b'Success' in adb('install',str(a.apk),timeout=90);installed=True
 path=adb('shell','pm','path',pkg).decode().strip().splitlines();assert len(path)==1 and path[0].startswith('package:')
 installed_sha=adb('shell','sha256sum',path[0].removeprefix('package:')).decode().split()[0];assert installed_sha==data['probe']['sha256']
 adb('shell','am','start','-W','-n',pkg+'/.ProbeActivity')
 def button(rows):
  if not any(r.get('text')=='READY: fixed offline core ECJ probe' for r in rows):return None
  found=[r for r in rows if r.get('text')=='RUN FIXED PROBE' and r.get('enabled')=='true' and r.get('clickable')=='true']
  if len(found)>1:raise RuntimeError('ambiguous button')
  return found[0] if found else None
 target=wait_for(button,30);m=re.fullmatch(r'\[(\d+),(\d+)\]\[(\d+),(\d+)\]',target['bounds']);assert m
 x1,y1,x2,y2=map(int,m.groups());assert x2>x1 and y2>y1
 adb('shell','input','tap',(x1+x2)//2,(y1+y2)//2)
 ref=data['host_reference'];expected='PASS: core ECJ + D8 ART\nCorrect: 2 / Rejected and cleaned: 3\nDEX1: '+ref['dex_sha256']+'\nDEX2: '+ref['fresh_dex_sha256']
 def success(rows):
  pid=adb('shell','pidof',pkg).decode().strip()
  if re.fullmatch(r'[0-9]+',pid):
   dump=adb('shell','dumpsys','meminfo',pid).decode(errors='replace')
   match=re.search(r'TOTAL PSS:\s*(\d+)',dump)
   if match:samples.append(int(match[1]))
  return expected if any(r.get('text')==expected for r in rows) else None
 wait_for(success,180)
 result={'status':'PASS_ACTUAL_X86_API35_ECJ433_CORE_D8_PROBE','actual_installed_apk_sha256':installed_sha,'dex_sha256':ref['dex_sha256'],'bad_source_rejected_and_partial_output_removed':True,'fresh_dex_sha256':ref['fresh_dex_sha256'],'actual_cases':5,'actual_ui_verified':True,'generated_code_loaded':False,'sdk_stub_in_probe':False,'sampled_pss_kib':samples,'actual_elapsed_seconds':round(time.monotonic()-start,3),'memory_note':'sampled only after UI polling, not peak or S25'}
finally:
 result['last_visible_owned_text']=last
 if installed:
  assert b'Success' in adb('uninstall',pkg,timeout=30)
  result['test_app_uninstalled']=not any(x.startswith(b'package:') for x in adb('shell','pm','path',pkg,ok=False).splitlines())
  assert result['test_app_uninstalled']
 adb('shell','rm','-f',remote,ok=False)
 with a.result.open('x') as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
print(json.dumps(result,sort_keys=True))
assert result['status']=='PASS_ACTUAL_X86_API35_ECJ433_CORE_D8_PROBE'
