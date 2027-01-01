"""Exact wrapper mechanism on Linux with synthetic C sibling, NOT llama runtime proof."""
import os,pathlib,re,subprocess,tempfile,time,json,select
root=pathlib.Path(__file__).parent
def read(pid):
 f=pathlib.Path(f"/proc/{pid}/stat")
 try:a=f.read_text();return a[a.rfind(")")+2:].split()
 except FileNotFoundError:return None
with tempfile.TemporaryDirectory() as d:
 p=pathlib.Path(d);w=p/'wrapper';real=p/'libagent_server.so'
 for src,out in [(root/'model_supervisor.c',w),(root/'fixture_sibling.c',real)]:subprocess.run(['cc','-std=c11','-O2','-Wall','-Wextra','-Werror',str(src),'-o',str(out)],check=True)
 gen='a'*32
 def run(mode,go=b'G', expected=0):
  folder=p/(mode+str(len(list(p.iterdir()))));folder.mkdir();(folder/'invalid-model071.gguf').write_bytes(b'NOPE')
  proc=subprocess.Popen([str(w),gen,mode],cwd=folder,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,bufsize=0)
  try:
   assert select.select([proc.stdout],[],[],3)[0];line=proc.stdout.readline().decode().strip()
   m=re.fullmatch(fr'SPAWN gen={gen} mode={mode} parent=(\d+) self=(\d+) child=(\d+)',line);assert m and int(m[1])==os.getpid() and int(m[2])==proc.pid
   child=int(m[3]);orig=read(child);assert orig and int(orig[1])==proc.pid
   if go:proc.stdin.write(go);proc.stdin.flush()
   else:proc.stdin.close()
   assert proc.wait(timeout=12)==expected;tail=proc.stdout.read().decode()
   assert ('GO gen='+gen in tail)==(go==b'G')
   assert re.search(fr'REAPED gen={gen} child={child} phase=\d+ exit=-?\d+ signal=\d+',tail)
   now=read(child);assert now is None or now[19]!=orig[19]
   assert (folder/'engine071.log').read_text()==('synthetic '+mode+'\n' if go==b'G' else '')
   assert (folder/'invalid-model071.gguf').read_bytes()==b'NOPE'
  finally:
   if not proc.stdin.closed:proc.stdin.close()
   if proc.poll() is None:proc.wait(timeout=5)
   proc.stdout.close()
 run('version',expected=0);run('invalid',expected=1);run('version',go=b'X',expected=75);run('version',go=b'',expected=75)
 for args in [[gen,'--help'],['../../unsafe','version'],[gen,'version','extra']]:
  with subprocess.Popen([str(w)]+args,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as pr:assert pr.wait(timeout=2)==64
 # fixed sibling symlink denied; no execution
 real.unlink();real.symlink_to('/bin/true')
 with subprocess.Popen([str(w),gen,'version'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as pr:assert pr.wait(timeout=2)==66
 print('PASS actual Linux fixed wrapper + synthetic C sibling: exact version/invalid argv, live direct fork GO, waitpid, wrong GO/EOF held, arbitrary mode/generation/args and symlink rejected, separate exact log; NOT llama or Android')
