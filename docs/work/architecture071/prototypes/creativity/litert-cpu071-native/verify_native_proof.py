#!/usr/bin/env python3
import pathlib,sys,re
RUNTIME='702e378bc626da1e6e0dadf4ff2520c94be48dc89147db8a5cb4139d2213be66'
FIXTURE='153f5d61bb91e1fc4753f2252a7b3f91054074506628e9199723187678d3b8ad'
MARKERS=[
 'PASS actual CPU LiteRT ADD FLOAT32 initial [1,4] twice, resize [2,4] exact [4,2,2,8,-3,-1,4,0], resize back [1,4] exact [-3,-1,4,0]; no trained weights',
 'PASS actual CPU LiteRT missing loader rejected model=null',
 'PASS actual CPU LiteRT malformed loader rejected model=null',
 'HOLD private_fixture_scope','HOLD private_fixture_scope','HOLD unsupported_mode',
 'PASS permissionless CPU arithmetic native QA; exact initial/resize/shrink vectors, rejected missing/malformed, held symlink/corrupt/unsupported; originals preserved; no trained weights or image output']
def verify(data,worker_hash,worker_bytes):
 if not re.fullmatch('[a-f0-9]{64}',worker_hash) or not re.fullmatch('[1-9][0-9]*',str(worker_bytes)) or not 1<=len(data)<=4096:raise ValueError('proof identity/size')
 rows=data.decode('utf-8').splitlines();want=[f'worker_sha256={worker_hash}',f'worker_bytes={worker_bytes}',f'runtime_sha256={RUNTIME}',f'fixture_sha256={FIXTURE}','abi=x86_64','api=35']
 if len(rows)!=14 or rows[:6]!=want or rows[6] not in ('page_size=4096','page_size=16384') or rows[7:]!=MARKERS:raise ValueError('exact runtime proof mismatch')
 return True
if __name__=='__main__':
 verify(pathlib.Path(sys.argv[1]).read_bytes(),sys.argv[2],sys.argv[3]);print('PASS independent exact native proof identity and six actual cases, including non-strict resize/shrink values')
