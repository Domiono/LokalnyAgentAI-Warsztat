"""Run only on a fresh isolated exact API35 emulator; no provisioning, no model, no NDK.
All adb commands are fixed allowlisted and only the disposable package is touched.
"""
import json,os,pathlib,re,subprocess,sys,time,hashlib
from verify_transport import PACKAGE,need,verify
FINGERPRINT='google/sdk_gphone64_x86_64/emu64xa:15/AE3A.240806.043/12960925:userdebug/dev-keys'
ADB_SHA='7c8042370cb04ad0f6ead179174d8cc52f119ffbcafdefe6db9a4db49b731f95'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 need(len(sys.argv)==4 and os.environ.get('BOB_PROOF_HARNESS_EPHEMERAL')=='1','explicit disposable QA only')
 adb,apk,d=map(lambda x:pathlib.Path(x).resolve(),sys.argv[1:]);need(sha(adb)==ADB_SHA and apk.is_file() and d.is_dir(),'pinned adb/apk/output')
 def call(args,seconds=15,cap=65536):
  p=subprocess.run([str(adb),*args],capture_output=True,timeout=seconds)
  need(len(p.stdout)<=cap and len(p.stderr)<=8192,'adb output bound')
  return p.returncode,p.stdout,p.stderr
 def exact(args):
  rc,out,err=call(args);need(rc==0 and not err,'adb guard');return out.decode().strip()
 devices=exact(['devices']).splitlines();need(len(devices)==2 and re.fullmatch(r'emulator-[0-9]+\tdevice',devices[1]),'exactly one emulator')
 serial=devices[1].split()[0]
 def run(*args,seconds=15,cap=65536):return call(['-s',serial,*args],seconds,cap)
 def ok(*args):
  rc,out,err=run(*args);need(rc==0 and not err,'adb command failure: '+args[0]);return out
 for key,value in [('ro.kernel.qemu','1'),('ro.build.version.sdk','35'),('ro.product.cpu.abi','x86_64'),('ro.build.fingerprint',FINGERPRINT),('sys.boot_completed','1')]:
  need(ok('shell','getprop',key).decode().strip()==value,'device identity '+key)
 need(ok('shell','am','get-current-user').decode().strip()=='0','current owner')
 need(ok('shell','pm','list','packages','--user','0',PACKAGE).strip()==b'','fresh package absent')
 evidence=[]
 def record(label,result,print_bytes=False):
  rc,out,err=result
  entry={'label':label,'rc':rc,'stdout_bytes':len(out),'stderr_bytes':len(err),'stdout_sha':hashlib.sha256(out).hexdigest(),'stderr_sha':hashlib.sha256(err).hexdigest()}
  # No user data: exact synthetic package or bounded documented command diagnostics only.
  if print_bytes:entry.update(stdout=out[:512].decode('utf-8','replace'),stderr=err[:512].decode('utf-8','replace'))
  evidence.append(entry);print(json.dumps(entry),flush=True);return rc,out,err
 def runas(*args):return run('shell','run-as',PACKAGE,*args)
 owned=False;logproc=None
 try:
  owned=True
  rc,out,err=record('install',run('install','--no-incremental',str(apk),seconds=30),True);need(rc==0 and b'Success' in out and not err,'install')
  # BEFORE Activity: distinguish run-as failure and missing files; do not suppress stderr or call status.
  rc,out,err=record('run_as_id_early',runas('/system/bin/id','-u'),True);need(rc==0 and not err and re.fullmatch(rb'[0-9]+\s*',out),'run-as id before launch');uid=int(out)
  need(uid>=10000,'app uid')
  rc,out,err=record('run_as_pwd_early',runas('/system/bin/pwd'),True);need(rc==0 and not err and out.strip() in [f'/data/user/0/{PACKAGE}'.encode(),f'/data/data/{PACKAGE}'.encode()],'app owner cwd')
  for path in ['files/proof.txt','no_backup/proof.txt']:
   rc,out,err=record('early_cat_'+path,runas('/system/bin/cat',path),True)
   # Absence only; never use status alone as absent/pass. stdout may carry Android merged diagnostics.
   msg=out+err;need(rc!=0 and b'No such file or directory' in msg and b'Permission denied' not in msg and b'not debuggable' not in msg,'fresh absent proof')
  # Stream only owned unique tag BEFORE launch. No global clear/no tail-window loss.
  events_file=d/'tag-stream.log'
  with events_file.open('wb') as l:
   logproc=subprocess.Popen([str(adb),'-s',serial,'logcat','-T','1','-v','threadtime','-s','BobProofHarness071:I','*:S'],stdout=l,stderr=subprocess.PIPE)
   time.sleep(.2)
   rc,out,err=record('activity_start',run('shell','am','start','-W','--user','0','-n',PACKAGE+'/.ProofActivity'),True)
   need(rc==0 and not err and b'Status: ok' in out and (PACKAGE+'/.ProofActivity').encode() in out,'launch')
   proof=legacy=None;last=None
   for i in range(20):
    last=runas('/system/bin/cat','no_backup/proof.txt')
    if last[0]==0 and not last[2] and last[1].startswith(b'case='):proof=last[1];break
    record('poll_no_backup_'+str(i),last,True);time.sleep(.5)
   record('no_backup_final',last,True);need(proof is not None,'owned proof missing')
   rc,raw,err=record('no_backup_exec_out',run('exec-out','run-as',PACKAGE,'/system/bin/cat','no_backup/proof.txt',cap=8192),True);need(rc==0 and not err and raw==proof,'raw transport mismatch')
   rc,legacy,err=record('legacy_direct_cat',runas('/system/bin/cat','files/proof.txt'),True);need(rc==0 and not err,'legacy proof missing')
   rc,raw,err=record('legacy_exec_out',run('exec-out','run-as',PACKAGE,'/system/bin/cat','files/proof.txt',cap=8192),True);need(rc==0 and not err and raw==legacy,'raw legacy transport mismatch')
   # This reproduces the previous two runners' exact command separately from successful cat.
   # It is a diagnostic observation, not the proof transport success criterion.
   bare_cat=record('legacy_bare_cat',runas('cat','files/proof.txt'),True)
   legacy_test=record('legacy_bare_test',runas('test','-f','files/proof.txt'),True)
   explicit_test=record('legacy_toybox_test',runas('/system/bin/toybox','test','-f','files/proof.txt'),True)
   # Direct run-as exec uses toybox stat/read rather than shell builtin ambiguity.
   for path in ['no_backup/proof.txt','files/proof.txt']:
    rc,s,err=record('stat_'+path,runas('/system/bin/stat','-c','%u:%a:%s',path),True)
    need(rc==0 and not err and s.strip()==f'{uid}:600:{len(proof)}'.encode(),'stat owner mode bytes')
   rc,out,err=record('run_as_id_late',runas('/system/bin/id','-u'),True);need(rc==0 and not err and int(out)==uid,'owner unchanged')
   pid_out=ok('shell','pidof',PACKAGE).strip();need(re.fullmatch(rb'[0-9]+',pid_out),'one app pid');pid=int(pid_out)
   # Visible UI is independently acquired from foreground Activity, not assumed from saved file.
   # Only this disposable package may be foreground and only its matching node is retained.
   rc,out,err=record('uiautomator',run('shell','uiautomator','dump','/data/local/tmp/bob-proof-harness071.xml',seconds=20),True);need(rc==0 and not err,'UI dump')
   xml=ok('exec-out','cat','/data/local/tmp/bob-proof-harness071.xml')
   ok('shell','rm','-f','/data/local/tmp/bob-proof-harness071.xml')
   time.sleep(.25);logproc.terminate();_,logerr=logproc.communicate(timeout=5);need(len(logerr)<=8192,'log stream diagnostics')
   logproc=None
  need(events_file.stat().st_size<=65536,'tag log bound');events=events_file.read_text('utf-8')
  print(events,flush=True)
  need(verify(proof,legacy,uid,pid,xml,events),'proof verifier')
  print('PASS actual Java-only proof transport; separate bare test rc='+str(legacy_test[0])+' toybox test rc='+str(explicit_test[0])+'; bare cat rc='+str(bare_cat[0])+'; no native/model claim',flush=True)
 finally:
  if logproc is not None:
   logproc.terminate()
   try:_,e=logproc.communicate(timeout=5);print('tag stream stderr',e[:512].decode('utf-8','replace'))
   except subprocess.TimeoutExpired:logproc.kill();logproc.communicate()
  # Log evidence available even on a failed proof; exact tag only, never unrelated logcat.
  tag=d/'tag-stream.log'
  if tag.is_file():print('tag-stream bytes',tag.stat().st_size,'sha',sha(tag));print(tag.read_bytes()[:65536].decode('utf-8','replace'))
  if owned:
   rc,out,err=record('cleanup_uninstall',run('uninstall',PACKAGE,seconds=30),True);need(rc==0 and b'Success' in out and not err,'cleanup')
   need(ok('shell','pm','list','packages','--user','0',PACKAGE).strip()==b'','cleanup package')
   ok('shell','rm','-f','/data/local/tmp/bob-proof-harness071.xml')
  (d/'transport-evidence.json').write_text(json.dumps(evidence,indent=2)+'\n')
if __name__=='__main__':main()
