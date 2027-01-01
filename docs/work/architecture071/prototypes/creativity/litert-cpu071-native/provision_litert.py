#!/usr/bin/env python3
"""Exact small official source/runtime archive pins; no trained weights or runtime execution."""
import hashlib,json,pathlib,stat,subprocess,sys,zipfile
HERE=pathlib.Path(__file__).resolve().parent
P=json.loads((HERE/'source-pins.json').read_text());PROOF=json.loads((HERE/'actual-host-proof.json').read_text())
def need(ok,error):
 if not ok:raise ValueError(error)
def hashfile(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def fetch(row,out):
 need(not out.exists() and not out.is_symlink(),'scratch collision')
 subprocess.run(['curl','--fail','--silent','--show-error','--location','--proto','=https','--proto-redir','=https','--max-time','90','--max-filesize',str(row['bytes']),row['url'],'-o',str(out)],check=True,timeout=95)
 need(out.stat().st_size==row['bytes'] and hashfile(out)==row['sha256'],'exact official archive SHA/size')
def unzip(archive,dest,expected):
 need(not dest.exists(),'destination collision')
 with zipfile.ZipFile(archive) as z:
  names=set();total=0
  for i in z.infolist():
   p=pathlib.PurePosixPath(i.filename);mode=i.external_attr>>16
   need(p.parts and not p.is_absolute() and all(x not in ('.','..') for x in p.parts) and '\\' not in i.filename and ':' not in p.parts[0] and i.filename not in names and not stat.S_ISLNK(mode) and not i.flag_bits&1,'unsafe archive entry')
   names.add(i.filename);total+=i.file_size
  need(len(names)==expected['members'] and total==expected['unpacked'] and total<=100*1024*1024 and z.testzip() is None,'archive member count/CRC/size')
  dest.mkdir(mode=0o700);z.extractall(dest)
def main():
 scratch=pathlib.Path(sys.argv[1]).resolve();need(scratch.is_dir(),'scratch')
 for key,name,folder in [('official_cpp_sdk','litert-sdk.zip','litert-sdk'),('official_cpu_aar','litert-cpu.aar','litert-aar')]:
  path=scratch/name;fetch(P[key],path);unzip(path,scratch/folder,PROOF['archives'][key]);print('verified',key,path.stat().st_size,hashfile(path),flush=True)
 sdk=scratch/'litert-sdk/litert_cc_sdk';aar=scratch/'litert-aar'
 for name,digest in P['actual_source_headers'].items():need(hashfile(sdk/name)==digest,'exact official C API header')
 for abi,d in PROOF['libs'].items():
  f=aar/'jni'/abi/'libLiteRt.so';need(f.stat().st_size==d['bytes'] and hashfile(f)==d['sha256'],'exact official runtime member')
 for n,d in PROOF['notices'].items():
  f=aar/n;need(f.stat().st_size==d['bytes'] and hashfile(f)==d['sha256'],'exact official notices')
 license=dict(P['license'],url='https://raw.githubusercontent.com/google-ai-edge/LiteRT/'+P['official_source_commit']+'/LICENSE');fetch(license,scratch/'sdk-source-LICENSE')
 print('PASS exact SDK/AAR CRC/header/runtime/notices and source Apache2 license; no weights',flush=True)
if __name__=='__main__':main()
