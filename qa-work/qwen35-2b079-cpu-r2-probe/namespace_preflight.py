"""Read-only no-model net namespace diagnostic. No external connection or route modification."""
import argparse,hashlib,json,os,pathlib,re,stat,subprocess,sys,platform
MAX=65536

def describe(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'lines':len(raw.splitlines()),'nonblank_lines':sum(bool(x.strip()) for x in raw.splitlines())}

def valid_proc4(raw):
 if raw==b'':return 'empty'
 lines=raw.splitlines()
 header=b'Iface Destination Gateway Flags RefCnt Use Metric Mask MTU Window IRTT'.split()
 if len(lines)==1 and lines[0].split()==header:return 'header_only'
 return 'hold'

def valid_proc6(raw):
 if raw==b'':return 'empty'
 zero=b'0'*32;loop=b'0'*31+b'1';counts={'reject_sentinel':0,'loopback_local':0}
 for line in raw.splitlines():
  c=line.split()
  if len(c)!=10 or any(not re.fullmatch(rb'[0-9a-f]{32}',c[i]) for i in [0,2,4]) or any(not re.fullmatch(rb'[0-9a-f]{2}',c[i]) for i in [1,3]) or any(not re.fullmatch(rb'[0-9a-f]{8}',c[i]) for i in [5,6,7,8]) or c[9]!=b'lo':return 'hold'
  if c[0]==c[2]==c[4]==zero and c[1]==c[3]==b'00' and c[5]==b'ffffffff' and c[8]==b'00200200':counts['reject_sentinel']+=1
  elif c[0]==loop and c[1]==b'80' and c[2]==c[4]==zero and c[3]==b'00' and c[5]==b'00000000' and c[8]==b'80200001':counts['loopback_local']+=1
  else:return 'hold'
 return counts if sum(counts.values())==len(raw.splitlines()) else 'hold'

def bounded(path):
 with pathlib.Path(path).open('rb') as f:raw=f.read(MAX+1)
 if len(raw)>MAX:raise ValueError('proc metadata size')
 return raw

def query_ip(ip,version):
 r=subprocess.run([ip,version,'route','show','table','all'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=10,check=False)
 if len(r.stdout)>MAX or len(r.stderr)>MAX:raise ValueError('ip output size')
 return {'exit':r.returncode,'stdout':describe(r.stdout),'stderr':describe(r.stderr),'no_routes':r.returncode==0 and not r.stdout.strip() and not r.stderr.strip()}

def namespace(parent_net,uid):
 assert platform.system()=='Linux' and platform.machine()=='x86_64'
 status=dict(line.split(':',1) for line in pathlib.Path('/proc/self/status').read_text().splitlines() if ':' in line)
 basic={'nonroot_exact_uid':uid!=0 and os.getuid()==uid and os.geteuid()==uid,'different_namespace':os.readlink('/proc/self/ns/net')!=parent_net,'no_effective_caps':int(status['CapEff'].strip(),16)==0,'no_permitted_caps':int(status['CapPrm'].strip(),16)==0,'no_new_privileges':status['NoNewPrivs'].strip()=='1'}
 dev=bounded('/proc/net/dev'); interfaces={line.split(b':',1)[0].strip() for line in dev.splitlines()[2:]};basic['only_loopback']=interfaces=={b'lo'}
 print('BOB077_PREFLIGHT_BASIC '+json.dumps(basic,sort_keys=True),flush=True)
 if not all(basic.values()):raise RuntimeError('HOLD namespace ownership/interface guard')
 ip='/usr/sbin/ip';real=pathlib.Path(ip).resolve(strict=True);st=real.stat();assert str(real) in ('/usr/bin/ip','/usr/sbin/ip') and stat.S_ISREG(st.st_mode) and st.st_uid==0 and not st.st_mode&0o022 and os.access(real,os.X_OK)
 with real.open('rb') as f:ipsha=hashlib.file_digest(f,'sha256').hexdigest()
 ipv4=query_ip(ip,'-4');ipv6=query_ip(ip,'-6')
 p4=bounded('/proc/net/route');p6=bounded('/proc/net/ipv6_route');v4=valid_proc4(p4);v6=valid_proc6(p6)
 receipt={'ip_sha256':ipsha,'ip4':ipv4,'ip6':ipv6,'proc4':{**describe(p4),'format':v4},'proc6':{**describe(p6),'format':v6},'proc_net_dev':describe(dev),'actual_only_lo':basic['only_loopback'],'no_external_probe':True,'model_or_runtime_acquisition':False}
 receipt['safe_empty_authoritative']=ipv4['no_routes'] and ipv6['no_routes'] and v4 in ('empty','header_only') and v6!='hold'
 print('BOB077_PREFLIGHT_ROUTES '+json.dumps(receipt,sort_keys=True),flush=True)
 if not receipt['safe_empty_authoritative']:raise RuntimeError('HOLD authoritative routes or proc format')
 print('PASS no authoritative IPv4/IPv6 routes, exact empty/header route metadata, only loopback, no model/runtime fetch',flush=True)

def selftest():
 header=b'Iface\tDestination\tGateway \tFlags\tRefCnt\tUse\tMetric\tMask\t\tMTU\tWindow\tIRTT\n';assert valid_proc4(b'')=='empty' and valid_proc4(header)=='header_only'
 assert valid_proc4(header+b'eth0 00000000 00000000 0001 0 0 0 00000000 0 0 0\n')=='hold';assert valid_proc4(b'\n')=='hold';assert valid_proc4(b'malformed')=='hold'
 z=b'0'*32;l=b'0'*31+b'1';sent=b' '.join([z,b'00',z,b'00',z,b'ffffffff',b'00000001',b'00000000',b'00200200',b'lo'])+b'\n';local=b' '.join([l,b'80',z,b'00',z,b'00000000',b'00000002',b'00000000',b'80200001',b'lo'])+b'\n';assert valid_proc6(b'')=='empty';assert valid_proc6(sent+local+sent)=={'reject_sentinel':2,'loopback_local':1}
 for bad in (sent.replace(b'lo',b'eth0'),sent.replace(b'00200200',b'00000001'),local.replace(l,b'2'+l[1:]),local.replace(b'80',b'00',1),b'\n'):
  assert valid_proc6(bad)=='hold'
 print('PASS metadata parser mutation controls; no namespace or network call')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['selftest','namespace']);p.add_argument('--parent-net');p.add_argument('--uid',type=int);a=p.parse_args()
 if a.mode=='selftest':selftest()
 else:namespace(a.parent_net,a.uid)
